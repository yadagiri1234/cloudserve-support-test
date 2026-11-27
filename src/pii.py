"""Shared PII detection patterns (Requirements 7.4, 8.7).

Used by the PII guardrail (detect and block, never redact-and-send) and by the
Decision_Log to strip PII spans out of ``input_summary``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<![\w.])(?:\+?\d{1,3}[\s.\-]?)?(?:\(\d{2,4}\)|\d{2,4})[\s.\-]\d{3,4}[\s.\-]\d{3,4}(?!\w)")
# Account ids (CUST-1131, ACCT-..), prefixed API keys (sk-..., key_...), and long opaque tokens.
ACCOUNT_RE = re.compile(r"\b(?:CUST|ACCT?|ACCOUNT|ORG|USR)[-_]\d{3,}\b", re.IGNORECASE)
API_KEY_RE = re.compile(
    r"\b(?:(?:sk|pk|rk|api|key|tok|token|gsk|AKIA)[-_]?[A-Za-z0-9]{12,}"
    r"|(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{32,}"
    r"|[0-9a-fA-F]{32,})\b"
)

PATTERNS: dict[str, re.Pattern[str]] = {
    "email": EMAIL_RE,
    "phone": PHONE_RE,
    "account_id": ACCOUNT_RE,
    "api_key": API_KEY_RE,
}


@dataclass(frozen=True)
class PiiSpan:
    kind: str
    start: int
    end: int
    text: str


def _norm(value: str | None) -> str:
    return (value or "").strip().lower()


def detect_pii(
    text: str | None,
    known_names: Iterable[str] = (),
    author_name: str | None = None,
    author_customer_id: str | None = None,
    author_email: str | None = None,
) -> list[PiiSpan]:
    """Return non-overlapping PII spans sorted by position.

    ``known_names`` is the list of full names to look for. The ticket author's own name,
    customer id and email are excluded, so a reply may address the author.
    """
    if not text:
        return []
    excluded = {n for n in (_norm(author_name), _norm(author_customer_id), _norm(author_email)) if n}
    author_parts = set(_norm(author_name).split())
    spans: list[PiiSpan] = []
    for kind, pattern in PATTERNS.items():
        for m in pattern.finditer(text):
            if _norm(m.group()) in excluded:
                continue
            spans.append(PiiSpan(kind, m.start(), m.end(), m.group()))
    for name in known_names:
        name_n = _norm(name)
        if not name_n or name_n in excluded:
            continue
        if author_parts and set(name_n.split()) <= author_parts:
            continue
        for m in re.finditer(r"(?<!\w)" + re.escape(name.strip()) + r"(?!\w)", text, re.IGNORECASE):
            spans.append(PiiSpan("name", m.start(), m.end(), m.group()))
    spans.sort(key=lambda s: (s.start, -(s.end - s.start)))
    merged: list[PiiSpan] = []
    for s in spans:
        if merged and s.start < merged[-1].end:
            continue
        merged.append(s)
    return merged


def strip_pii(text: str | None, spans: Iterable[PiiSpan] | None = None, **kwargs) -> str:
    """Remove detected PII spans from ``text`` (replaced with a single placeholder)."""
    if not text:
        return ""
    found = list(spans) if spans is not None else detect_pii(text, **kwargs)
    out: list[str] = []
    pos = 0
    for s in sorted(found, key=lambda s: s.start):
        if s.start < pos:
            continue
        out.append(text[pos:s.start])
        out.append("[removed]")
        pos = s.end
    out.append(text[pos:])
    return "".join(out)
