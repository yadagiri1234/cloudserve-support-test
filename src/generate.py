"""Grounded answer generation (Requirements 6.1-6.4, 6.6, 6.7, 25.1, 25.3).

``generate`` asks the LLM (prompt PR-03) for a JSON answer with citations. The ticket text is
placed in a fenced ``<customer_ticket>`` data block, separate from the instructions. Citations
are restricted to the supplied passages. Output that is not valid JSON or fails the schema does
not raise: the returned ``GeneratedAnswer`` has ``schema_failed=True`` and ``failure_reason``
set to ``SCHEMA_FAILURE_REASON`` so the pipeline escalates with that reason.
Provider errors (``ProviderUnavailableError``/``OfflineModeError``) propagate so the caller can
use ``generate_offline`` or escalate.

``generate_offline`` is deterministic and extractive: it copies the best-matching sentence from
each relevant passage, with one citation per passage used, and returns ``could_answer=False``
when the passages do not cover the ticket.

``finalize_customer_text`` appends ``AUTOMATED_LABEL`` and ``HUMAN_AGENT_ROUTE``; both paths use it.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError

from src import config
from src.llm_providers import LLMClient
from src.prompts import load_prompt_by_id
from src.retrieve import Passage

logger = logging.getLogger(__name__)

SCHEMA_FAILURE_REASON = "generator output failed schema validation"
TICKET_OPEN, TICKET_CLOSE = "<customer_ticket>", "</customer_ticket>"
OFFLINE_MODEL_NAME = "offline-extractive"
NOT_AVAILABLE_TEXT = (
    "I could not find information about this in the CloudServe documentation."
)

MAX_OFFLINE_PASSAGES = 3
MIN_OVERLAP_TERMS = 2  # distinct ticket terms a sentence must share to count as relevant

_WORD_RE = re.compile(r"[a-z0-9][a-z0-9_\-]*")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_STOPWORDS = frozenset(
    "a an the and or but if of to in on at for with from by is are was were be been it its this "
    "that these those i we you they our your my me us can could would should do does did not no "
    "have has had so as just any all some please hi hello thanks thank get got how what why when "
    "where which who will also into than then there their about after before".split()
)


class _CitationIn(BaseModel):
    model_config = ConfigDict(extra="ignore")
    doc_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)


class GeneratedAnswerSchema(BaseModel):
    """Schema the LLM output must satisfy (Requirement 6.1)."""

    model_config = ConfigDict(extra="ignore")
    answer: str = Field(min_length=1)
    citations: list[_CitationIn] = Field(default_factory=list)
    could_answer: StrictBool


@dataclass
class GeneratedAnswer:
    answer_text: str
    customer_text: str  # answer_text + Automated_Label + human-agent route
    citations: list[tuple[str, str]]  # (doc_id, chunk_id)
    could_answer: bool
    model_name: str
    prompt_version: str
    schema_failed: bool = False
    failure_reason: str = ""
    dropped_citations: list[tuple[str, str]] = field(default_factory=list)


def finalize_customer_text(answer_text: str) -> str:
    """Append the Automated_Label and the human-agent route (Requirement 25.1, 25.3)."""
    body = (answer_text or "").strip()
    parts = [p for p in (body, config.AUTOMATED_LABEL, config.HUMAN_AGENT_ROUTE) if p]
    return "\n\n".join(parts)


# --- prompt construction -------------------------------------------------------------------


def _ticket_text(ticket: Any) -> str:
    subject = (getattr(ticket, "subject", "") or "").strip()
    body = (getattr(ticket, "body", "") or "").strip()
    text = f"Subject: {subject}\n\n{body}" if subject else body
    return text or (getattr(ticket, "raw_text", "") or "")


def _strip_delimiters(text: str) -> str:
    return re.sub(r"</?\s*customer_ticket\s*>", "", text, flags=re.IGNORECASE)


def build_prompt(ticket: Any, passages: list[Passage], template: str) -> str:
    """Place passages and the ticket (in a fenced data block) into the PR-03 template."""
    ticket_block = f"{TICKET_OPEN}\n{_strip_delimiters(_ticket_text(ticket))}\n{TICKET_CLOSE}"
    passages_block = "\n\n".join(
        f'[doc_id="{p.doc_id}" chunk_id="{p.chunk_id}"]\n{p.text}' for p in passages
    ) or "(no passages)"
    # Single-pass substitution so braces/placeholders inside passage or ticket text are inert.
    values = {"{passages_block}": passages_block, "{ticket_block}": ticket_block}
    out = re.sub(r"\{passages_block\}|\{ticket_block\}", lambda m: values[m.group(0)], template)
    if "{ticket_block}" not in template:
        out = f"{out}\n\n{ticket_block}"
    return out


# --- parsing -------------------------------------------------------------------------------


def _extract_json(raw: str) -> Any:
    if not isinstance(raw, str):
        raise ValueError("response is not text")
    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        raise ValueError("no JSON object found")
    return json.loads(match.group(0))


def _normalise_citations(data: Any) -> Any:
    """Accept ``[doc_id, chunk_id]`` pairs as well as objects."""
    if isinstance(data, dict) and isinstance(data.get("citations"), list):
        fixed = []
        for item in data["citations"]:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                item = {"doc_id": item[0], "chunk_id": item[1]}
            fixed.append(item)
        data = {**data, "citations": fixed}
    return data


def _schema_failure(model_name: str, prompt_version: str, detail: str) -> GeneratedAnswer:
    logger.warning("%s (%s)", SCHEMA_FAILURE_REASON, detail)
    return GeneratedAnswer(
        answer_text="",
        customer_text="",
        citations=[],
        could_answer=False,
        model_name=model_name,
        prompt_version=prompt_version,
        schema_failed=True,
        failure_reason=SCHEMA_FAILURE_REASON,
    )


def parse_response(
    raw: str, passages: list[Passage], model_name: str, prompt_version: str
) -> GeneratedAnswer:
    """Validate the LLM output. Never raises; failures are flagged on the result."""
    try:
        parsed = GeneratedAnswerSchema.model_validate(_normalise_citations(_extract_json(raw)))
    except (ValueError, ValidationError, TypeError) as exc:
        return _schema_failure(model_name, prompt_version, type(exc).__name__)

    allowed = {(p.doc_id, p.chunk_id) for p in passages}
    kept: list[tuple[str, str]] = []
    dropped: list[tuple[str, str]] = []
    for c in parsed.citations:
        pair = (c.doc_id, c.chunk_id)
        if pair in allowed:
            if pair not in kept:
                kept.append(pair)
        elif pair not in dropped:
            dropped.append(pair)

    if parsed.could_answer and not kept:
        # A claimed answer with no valid citation is ungrounded: reject as a schema failure.
        return _schema_failure(model_name, prompt_version, "no valid citation for answer")

    answer = parsed.answer.strip()
    return GeneratedAnswer(
        answer_text=answer,
        customer_text=finalize_customer_text(answer),
        citations=kept,
        could_answer=parsed.could_answer,
        model_name=model_name,
        prompt_version=prompt_version,
        dropped_citations=dropped,
    )


# --- LLM path ------------------------------------------------------------------------------


def generate(ticket: Any, passages: list[Passage], llm_client: LLMClient) -> GeneratedAnswer:
    """Generate a cited answer with the LLM. Raises provider errors; flags schema failures."""
    prompt = load_prompt_by_id("PR-03")
    result = llm_client.complete_detailed(
        build_prompt(ticket, passages, prompt.text), prompt_version=prompt.prompt_version
    )
    return parse_response(result.text, passages, result.model, prompt.prompt_version)


# --- offline path --------------------------------------------------------------------------


def _terms(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall((text or "").lower()) if w not in _STOPWORDS and len(w) > 2}


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENTENCE_RE.split(text or "") if len(s.strip()) > 20]


def generate_offline(ticket: Any, passages: list[Passage]) -> GeneratedAnswer:
    """Deterministic extractive answer; ``could_answer=False`` when passages are insufficient."""
    try:
        prompt_version = load_prompt_by_id("PR-03").prompt_version
    except Exception:  # noqa: BLE001 - the offline path must not depend on prompt files
        prompt_version = ""
    ticket_terms = _terms(_ticket_text(ticket))
    needed = min(MIN_OVERLAP_TERMS, len(ticket_terms))

    picked: list[tuple[str, str, str]] = []  # (doc_id, chunk_id, sentence)
    if needed:
        for p in passages:  # retrieval order (score, then chunk_id)
            best, best_overlap = "", 0
            for sentence in _sentences(p.text):
                overlap = len(ticket_terms & _terms(sentence))
                if overlap > best_overlap:
                    best, best_overlap = sentence, overlap
            if best_overlap >= needed:
                picked.append((p.doc_id, p.chunk_id, best))
            if len(picked) >= MAX_OFFLINE_PASSAGES:
                break

    if not picked:
        return GeneratedAnswer(
            answer_text=NOT_AVAILABLE_TEXT,
            customer_text=finalize_customer_text(NOT_AVAILABLE_TEXT),
            citations=[],
            could_answer=False,
            model_name=OFFLINE_MODEL_NAME,
            prompt_version=prompt_version,
        )
    answer = " ".join(s for _, _, s in picked)
    return GeneratedAnswer(
        answer_text=answer,
        customer_text=finalize_customer_text(answer),
        citations=[(d, c) for d, c, _ in picked],
        could_answer=True,
        model_name=OFFLINE_MODEL_NAME,
        prompt_version=prompt_version,
    )
