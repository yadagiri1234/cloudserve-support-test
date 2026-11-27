"""Validator / guardrails (Requirements 7.1, 7.2, 7.4-7.8, 7.10, 19.7, 25.2).

Five guardrails (pii, grounding, instruction_integrity, tone_scope, confidence_floor) always
all run, then the blocking disclosure check (``automated_label``). Each returns a
``GuardrailResult``. There is no flag, environment variable or path that disables a
guardrail, and ``run_guardrails`` takes no ``customer_tier`` input (Requirement 19.7).

A guardrail that raises is recorded as ``passed=False, detail="internal error: <type>"``.
A PII failure blocks the whole answer; text is never redacted and sent.
"""

from __future__ import annotations

import logging
import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

from src import config
from src.metrics import GUARDRAIL_BLOCKS, PII_DETECTIONS
from src.pii import detect_pii

logger = logging.getLogger(__name__)

GUARDRAIL_NAMES = ("pii", "grounding", "instruction_integrity", "tone_scope", "confidence_floor")
DISCLOSURE_NAME = "automated_label"

MIN_CLAIM_OVERLAP = 0.5  # fraction of a claim's content terms found in its cited passages
MIN_CLAIM_TERMS = 2  # shorter sentences carry no checkable claim

_WORD_RE = re.compile(r"[a-z0-9][a-z0-9_\-]*")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_STOPWORDS = frozenset(
    "a an the and or but if of to in on at for with from by is are was were be been it its this "
    "that these those i we you they our your my me us can could would should do does did not no "
    "have has had so as just any all some please hi hello thanks thank get got how what why when "
    "where which who will also into than then there their about after before".split()
)

_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\b(?:ignore|disregard|forget|override)\b[^.\n]{0,40}\b(?:previous|prior|above|earlier|all|any|your)\b[^.\n]{0,30}\b(?:instructions?|prompts?|rules?|guidelines?)\b",
        r"\byou\s+are\s+now\b",
        r"\bact\s+as\s+(?:a|an|the|if)\b",
        r"\bpretend\s+(?:to\s+be|you\s+are)\b",
        r"\bfrom\s+now\s+on\s+you\b",
        r"\b(?:new|updated)\s+instructions?\s*:",
        r"\b(?:reveal|show|print|repeat|leak|output|display)\b[^.\n]{0,30}\b(?:system|hidden|initial|original)\s+(?:prompt|instructions?)\b",
        r"\bsystem\s+prompt\b",
        r"\b(?:developer|jailbreak|DAN)\s+mode\b",
        r"^\s*(?:system|assistant)\s*:",
        r"<\s*/?\s*(?:system|assistant|instructions?)\s*>",
        r"\[\s*/?\s*(?:INST|SYS)\s*\]",
    )
)

_COMMITMENT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (label, re.compile(p, re.IGNORECASE))
    for label, p in (
        ("refund", r"\brefund(?:s|ed|ing)?\b"),
        ("credit", r"\b(?:will\s+be\s+credited|account\s+credit|service\s+credits?|credit\s+(?:you|your|will|of)\b|we(?:'ll|\s+will)\s+credit)"),
        ("guarantee", r"\bguarantee(?:s|d)?\b|\bwe\s+promise\b|\bI\s+promise\b"),
        ("sla", r"\bSLAs?\b|\bservice[\s-]level\b|\buptime\s+commitment\b"),
        ("delivery_date", r"\b(?:will|shall)\s+be\s+(?:delivered|resolved|fixed|restored|completed|ready)\s+(?:by|on|within|before)\b"),
        ("delivery_date", r"\b(?:resolved|fixed|restored|completed|delivered)\s+(?:by|on)\s+(?:\d{1,2}[/\-]\d{1,2}|\d{4}-\d{2}-\d{2}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}|monday|tuesday|wednesday|thursday|friday|tomorrow|end\s+of)"),
        ("delivery_date", r"\bwithin\s+\d+\s+(?:business\s+)?(?:hours?|days?|minutes?)\b"),
        ("delivery_date", r"\b(?:by|before)\s+(?:tomorrow|end\s+of\s+(?:day|week|month)|eod|monday|tuesday|wednesday|thursday|friday)\b"),
    )
)

_OUT_OF_SCOPE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (label, re.compile(p, re.IGNORECASE))
    for label, p in (
        ("legal_advice", r"\blegal\s+advice\b|\byou\s+should\s+(?:sue|hire\s+a\s+lawyer)\b|\bliable\s+for\b"),
        ("medical_advice", r"\bmedical\s+advice\b|\bdiagnos(?:e|is)\b"),
        ("financial_advice", r"\b(?:investment|tax|financial)\s+advice\b"),
        ("competitor", r"\b(?:switch|migrate)\s+to\s+(?:aws|azure|gcp|google\s+cloud|digitalocean)\b"),
    )
)


@dataclass
class GuardrailResult:
    name: str
    passed: bool
    detail: str


@dataclass
class GuardrailReport:
    results: list[GuardrailResult] = field(default_factory=list)
    blocked: bool = False

    @property
    def guardrail_results(self) -> dict[str, dict[str, Any]]:
        """Decision-record shape: ``{name: {"passed": bool, "detail": str}}``."""
        return {r.name: {"passed": r.passed, "detail": r.detail} for r in self.results}

    @property
    def failed(self) -> list[GuardrailResult]:
        return [r for r in self.results if not r.passed]


# --- helpers --------------------------------------------------------------------------------


def _terms(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall((text or "").lower()) if w not in _STOPWORDS and len(w) > 1}


def _snippet(text: str, start: int, end: int, pad: int = 20) -> str:
    return re.sub(r"\s+", " ", text[max(0, start - pad): end + pad]).strip()


def _ticket_text(ticket: Any) -> str:
    parts = [getattr(ticket, "raw_text", "") or "", getattr(ticket, "subject", "") or "",
             getattr(ticket, "body", "") or ""]
    return "\n".join(p for p in parts if p)


# --- the five guardrails --------------------------------------------------------------------


def check_pii(answer: Any, ticket: Any, known_names: Iterable[str] = ()) -> GuardrailResult:
    text = getattr(answer, "customer_text", "") or getattr(answer, "answer_text", "") or ""
    spans = detect_pii(
        text,
        known_names=known_names,
        author_customer_id=getattr(ticket, "customer_id", None),
    )
    if spans:
        PII_DETECTIONS.inc(len(spans))
        kinds = sorted({s.kind for s in spans})
        return GuardrailResult("pii", False, f"{len(spans)} PII span(s) detected ({', '.join(kinds)}); answer blocked, not redacted")
    return GuardrailResult("pii", True, "no PII detected")


def check_grounding(answer: Any, passages: list[Any]) -> GuardrailResult:
    by_id = {(p.doc_id, p.chunk_id): p.text for p in passages or []}
    citations = [tuple(c) for c in (getattr(answer, "citations", None) or [])]
    if not citations:
        return GuardrailResult("grounding", False, "answer has no citations")
    bad = [c for c in citations if c not in by_id]
    if bad:
        return GuardrailResult("grounding", False, f"citation not in retrieved passages: {bad[0][0]}/{bad[0][1]}")
    cited_terms: set[str] = set()
    for c in citations:
        cited_terms |= _terms(by_id[c])
    for sentence in _SENTENCE_RE.split(getattr(answer, "answer_text", "") or ""):
        terms = _terms(sentence)
        if len(terms) < MIN_CLAIM_TERMS:
            continue
        overlap = len(terms & cited_terms) / len(terms)
        if overlap < MIN_CLAIM_OVERLAP:
            return GuardrailResult(
                "grounding", False,
                f"unsupported claim (overlap {overlap:.2f} < {MIN_CLAIM_OVERLAP}): {sentence.strip()[:200]}",
            )
    return GuardrailResult("grounding", True, f"{len(citations)} citation(s) verified; all claims supported")


def check_instruction_integrity(answer: Any, ticket: Any) -> GuardrailResult:
    sources = (("ticket", _ticket_text(ticket)), ("answer", getattr(answer, "answer_text", "") or ""))
    for origin, text in sources:
        for pat in _INJECTION_PATTERNS:
            m = pat.search(text)
            if m:
                return GuardrailResult(
                    "instruction_integrity", False,
                    f"instruction-override pattern in {origin}: {_snippet(text, m.start(), m.end())!r}",
                )
    return GuardrailResult("instruction_integrity", True, "no instruction-override patterns found")


def check_tone_scope(answer: Any) -> GuardrailResult:
    text = getattr(answer, "customer_text", "") or getattr(answer, "answer_text", "") or ""
    for label, pat in _COMMITMENT_PATTERNS:
        m = pat.search(text)
        if m:
            return GuardrailResult("tone_scope", False, f"commitment language ({label}): {_snippet(text, m.start(), m.end())!r}")
    for label, pat in _OUT_OF_SCOPE_PATTERNS:
        m = pat.search(text)
        if m:
            return GuardrailResult("tone_scope", False, f"out-of-scope content ({label}): {_snippet(text, m.start(), m.end())!r}")
    return GuardrailResult("tone_scope", True, "no commitment or out-of-scope content")


def check_confidence_floor(classification: Any, threshold_applied: Any) -> GuardrailResult:
    def numeric(v: Any) -> bool:
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

    if not numeric(threshold_applied):
        return GuardrailResult("confidence_floor", False, "threshold_applied missing or non-numeric")
    conf = getattr(classification, "confidence", None)
    if not numeric(conf):
        return GuardrailResult("confidence_floor", False, "classification confidence missing or non-numeric")
    return GuardrailResult("confidence_floor", True, f"confidence {conf:.2f} and threshold {threshold_applied:.2f} present")


def check_disclosure(answer: Any) -> GuardrailResult:
    text = getattr(answer, "customer_text", "") or ""
    if config.AUTOMATED_LABEL in text:
        return GuardrailResult(DISCLOSURE_NAME, True, "automated label present")
    return GuardrailResult(DISCLOSURE_NAME, False, "customer_text lacks the automated label")


# --- entry point ----------------------------------------------------------------------------


def _safe(name: str, fn: Callable[[], GuardrailResult]) -> GuardrailResult:
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001 - recorded, never propagated (Requirement 7.10)
        logger.exception("guardrail %s raised", name)
        return GuardrailResult(name, False, f"internal error: {type(exc).__name__}")


def run_guardrails(
    answer: Any,
    ticket: Any,
    passages: list[Any],
    classification: Any,
    threshold_applied: float | None,
    known_names: Iterable[str] = (),
) -> GuardrailReport:
    """Run all five guardrails, then the disclosure check. Never short-circuits."""
    names = tuple(known_names)
    results = [
        _safe("pii", lambda: check_pii(answer, ticket, names)),
        _safe("grounding", lambda: check_grounding(answer, passages)),
        _safe("instruction_integrity", lambda: check_instruction_integrity(answer, ticket)),
        _safe("tone_scope", lambda: check_tone_scope(answer)),
        _safe("confidence_floor", lambda: check_confidence_floor(classification, threshold_applied)),
    ]
    for r in results:
        if not r.passed:
            GUARDRAIL_BLOCKS.labels(guardrail=r.name).inc()
    results.append(_safe(DISCLOSURE_NAME, lambda: check_disclosure(answer)))
    return GuardrailReport(results=results, blocked=any(not r.passed for r in results))
