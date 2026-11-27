"""Shared conventions for Documentation_Track drafts (Requirement 26).

Every draft is Markdown under ``docs/submission/``, starts with DRAFT_BANNER,
confines generated text to a GENERATED:START / GENERATED:END region, and fills
user-judgement fields only through ``todo()`` or ``suggestion()``.
"""
from __future__ import annotations

import re
import warnings
from pathlib import Path
from typing import Iterable

DRAFT_BANNER = (
    "<!-- DRAFT: AI-generated. Review and edit before use. -->\n"
    "> **Draft notice.** This file was generated from measured evidence. "
    "Review every section before submitting."
)
SUGGESTION_LABEL = "SUGGESTION - user to confirm or replace"
GENERATED_START = "<!-- GENERATED:START -->"
GENERATED_END = "<!-- GENERATED:END -->"

SUBMISSION_DIR = Path(__file__).resolve().parents[2] / "docs" / "submission"

_MONTHS = (
    "jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
    "aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?"
)
_SCHEDULE_PATTERNS = [
    re.compile(r"\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?"),
    re.compile(r"\b\d{1,2}[/.]\d{1,2}[/.]\d{2,4}\b"),
    re.compile(rf"\b(?:{_MONTHS})\.?\s+\d{{1,2}}(?:st|nd|rd|th)?\b", re.IGNORECASE),
    re.compile(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{_MONTHS})\b", re.IGNORECASE),
    re.compile(r"\b(?:week|day)\s*#?\d+\b", re.IGNORECASE),
    re.compile(r"\b(?:deadline|milestone|timeline|schedule)s?\b", re.IGNORECASE),
]


def todo(field_name: str) -> str:
    """Placeholder for a field no evidence source provides."""
    return f"TODO(user): {field_name}"


def suggestion(text: str) -> str:
    """Prefix generated text in a user-judgement field with the Suggestion_Label."""
    return f"{SUGGESTION_LABEL}: {text}"


def cite(source_file: str, evidence_id_or_metric: str) -> str:
    """Suffix naming the source file and Evidence_ID or metric of a computed value."""
    return f"(source: {source_file}, {evidence_id_or_metric})"


def render_with_banner(body: str) -> str:
    return f"{DRAFT_BANNER}\n\n{body}"


def _has_both_markers(text: str) -> bool:
    start = text.find(GENERATED_START)
    return start != -1 and text.find(GENERATED_END, start + len(GENERATED_START)) != -1


def write_marked_region(existing_text: str | None, generated_body: str) -> str:
    """Return the new file content.

    - ``None`` (no file): banner first, then the body between the markers.
    - Both markers present: only the text between them is replaced.
    - Otherwise: ``existing_text`` is returned unchanged (callers use
      ``write_draft`` or ``has_markers`` to warn naming the file).
    """
    # Requirement or task text can quote the marker strings; escape them so the
    # body never closes or reopens the region (keeps regeneration idempotent).
    body = (generated_body.strip("\n")
            .replace(GENERATED_START, GENERATED_START.replace("<", "&lt;", 1))
            .replace(GENERATED_END, GENERATED_END.replace("<", "&lt;", 1)))
    if existing_text is None:
        return render_with_banner(f"{GENERATED_START}\n{body}\n{GENERATED_END}\n")
    if not _has_both_markers(existing_text):
        return existing_text
    start = existing_text.find(GENERATED_START) + len(GENERATED_START)
    end = existing_text.find(GENERATED_END, start)
    return f"{existing_text[:start]}\n{body}\n{existing_text[end:]}"


def has_markers(text: str) -> bool:
    return _has_both_markers(text)


def write_draft(path: str | Path, generated_body: str) -> bool:
    """Write a draft file via ``write_marked_region``. Returns True if written.

    An existing file lacking both markers is left untouched and a warning
    naming the file is issued.
    """
    p = Path(path)
    existing = p.read_text(encoding="utf-8") if p.exists() else None
    if existing is not None and not _has_both_markers(existing):
        warnings.warn(
            f"{p.name}: GENERATED markers missing; file left untouched", stacklevel=2
        )
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as fh:
        fh.write(write_marked_region(existing, generated_body))
    return True


def count_todo_markers(text: str) -> int:
    return text.count("TODO(user)")


def contains_schedule_content(
    text: str, run_timestamp_utc: Iterable[str] = ()
) -> bool:
    """True if text has schedule/timeline/date content.

    Strings in ``run_timestamp_utc`` (copied from the Run_History_File) are
    exempt.
    """
    for ts in sorted(set(run_timestamp_utc), key=len, reverse=True):
        if ts:
            text = text.replace(ts, " ")
    return any(p.search(text) for p in _SCHEDULE_PATTERNS)
