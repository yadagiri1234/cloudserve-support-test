"""Traceability completeness check (Requirements 20.5, 20.6, 20.7).

Pure, I/O-free helpers: a row set is checked for blank link columns and for
requirement ids 1-38 that have no row at all. ``render_traceability_table``
formats rows as Markdown and never invents a ``source_module`` or ``test_id``.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Iterable, Optional

from evaluation.drafts.governance import REQUIREMENT_SOURCE_MODULES

__all__ = [
    "TraceabilityRow",
    "TraceabilityGap",
    "REQUIREMENT_SOURCE_MODULES",
    "LINK_COLUMNS",
    "check_traceability_completeness",
    "missing_requirements",
    "render_traceability_table",
]


@dataclass(frozen=True)
class TraceabilityRow:
    requirement_id: int | str
    design_component: Optional[str] = None
    task_id: Optional[str] = None
    source_module: Optional[str] = None
    test_id: Optional[str] = None


@dataclass(frozen=True)
class TraceabilityGap:
    requirement_id: int | str
    missing_links: tuple[str, ...]


# Link columns in column order (everything except requirement_id).
LINK_COLUMNS: tuple[str, ...] = tuple(f.name for f in fields(TraceabilityRow))[1:]


def _blank(value: object) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def check_traceability_completeness(rows: Iterable[TraceabilityRow]) -> list[TraceabilityGap]:
    """One gap per row with at least one None/blank link column; none for full rows."""
    gaps: list[TraceabilityGap] = []
    for row in rows:
        missing = tuple(c for c in LINK_COLUMNS if _blank(getattr(row, c)))
        if missing:
            gaps.append(TraceabilityGap(row.requirement_id, missing))
    return gaps


def _as_int(value: object) -> Optional[int]:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def missing_requirements(
    rows: Iterable[TraceabilityRow], expected: Iterable[int] = range(1, 39)
) -> list[int]:
    """Expected requirement ids that have no row at all, ascending."""
    present = {_as_int(r.requirement_id) for r in rows}
    return sorted(i for i in set(expected) if i not in present)


def _cell(value: object) -> str:
    return "" if value is None else str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_traceability_table(rows: Iterable[TraceabilityRow]) -> str:
    """Markdown coverage table; blank values stay blank."""
    lines = [
        "| Requirement | Design component | Task | Source module | Test |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        cells = [r.requirement_id, r.design_component, r.task_id, r.source_module, r.test_id]
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    return "\n".join(lines) + "\n"
