"""Traceability tests (Requirements 20.2, 20.4, 20.5, 20.6, 20.7).

Parses ``docs/traceability.md`` and fails, naming the requirement and the
missing link, when the coverage table is incomplete. Uses only files inside
the repository, so it runs in a clean checkout.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from evaluation.drafts.traceability_check import (
    TraceabilityRow,
    check_traceability_completeness,
    missing_requirements,
)

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "traceability.md"

# Requirement 20.4: acceptance criterion -> requirements.
EXPECTED_A_MAP = {
    "A1": {1, 24},
    "A2": {2},
    "A3": {3},
    "A4": {4},
    "A5": {5},
    "A6": {6},
    "A7": {7, 25},
    "A8": {8},
    "A9": {1, 11, 15},
    "A10": {15, 16},
    "A11": {9, 10, 11, 12},
    "A12": {18},
}


def _section(text: str, heading_prefix: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    inside = False
    for line in lines:
        if line.startswith("## "):
            if inside:
                break
            inside = line.startswith(heading_prefix)
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


def _table_rows(section: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in section.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:]  # drop header


def _doc_text() -> str:
    assert DOC.is_file(), f"missing {DOC}"
    return DOC.read_text(encoding="utf-8")


def parse_coverage_rows(text: str | None = None) -> list[TraceabilityRow]:
    section = _section(text if text is not None else _doc_text(), "## 6.")
    rows = []
    for cells in _table_rows(section):
        cells = (cells + [""] * 5)[:5]
        rows.append(TraceabilityRow(cells[0], cells[1], cells[2], cells[3], cells[4]))
    return rows


def parse_a_mapping(text: str | None = None) -> dict[str, set[int]]:
    section = _section(text if text is not None else _doc_text(), "## 2.")
    mapping: dict[str, set[int]] = {}
    for cells in _table_rows(section):
        if len(cells) >= 3 and re.fullmatch(r"A\d+", cells[0]):
            mapping[cells[0]] = {int(n) for n in re.findall(r"\d+", cells[2])}
    return mapping


def describe_failures(rows: list[TraceabilityRow]) -> list[str]:
    msgs = [
        f"requirement {i} has no row"
        for i in missing_requirements(rows, range(1, 39))
    ]
    msgs += [
        f"requirement {g.requirement_id} is missing: {', '.join(g.missing_links)}"
        for g in check_traceability_completeness(rows)
    ]
    return msgs


def test_coverage_table_is_complete_for_requirements_1_to_38():
    problems = describe_failures(parse_coverage_rows())
    assert not problems, "traceability gaps:\n" + "\n".join(problems)


def test_a_criteria_map_to_requirement_20_4_requirements():
    mapping = parse_a_mapping()
    problems = []
    for crit, expected in EXPECTED_A_MAP.items():
        if crit not in mapping:
            problems.append(f"{crit} is absent from the A-criterion mapping table")
        elif mapping[crit] != expected:
            problems.append(
                f"{crit} maps to {sorted(mapping[crit])}, expected {sorted(expected)}"
            )
    assert not problems, "\n".join(problems)


def test_incomplete_fixture_failure_message_names_requirement_and_link():
    rows = [
        TraceabilityRow(1, "Config", "1.1", "src/config.py", "tests/a.py::test_x"),
        TraceabilityRow(2, "Ingest", "2.1", "", "tests/a.py::test_y"),
        TraceabilityRow(4, "Retriever", None, "src/retrieve.py", None),
    ]
    msgs = describe_failures(rows)
    joined = "\n".join(msgs)
    assert "requirement 2 is missing: source_module" in joined
    assert "requirement 4 is missing: task_id, test_id" in joined
    assert "requirement 3 has no row" in joined
    assert "requirement 1 " not in joined


def _split_modules(cell: str) -> list[str]:
    return [p.strip().strip("`") for p in cell.split(" + ") if p.strip()]


def test_cited_source_modules_exist():
    missing = []
    for row in parse_coverage_rows():
        for mod in _split_modules(row.source_module or ""):
            if not (ROOT / mod).exists():
                missing.append(f"requirement {row.requirement_id}: {mod}")
    assert not missing, "source modules not found:\n" + "\n".join(missing)


def test_cited_tests_resolve_to_existing_functions():
    missing = []
    for row in parse_coverage_rows():
        test_id = (row.test_id or "").strip().strip("`")
        path_part, _, func = test_id.partition("::")
        path = ROOT / path_part
        if not path_part or not func or not path.is_file():
            missing.append(f"requirement {row.requirement_id}: {test_id!r} (file or function missing)")
            continue
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        names = {
            n.name
            for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        if func not in names:
            missing.append(f"requirement {row.requirement_id}: {test_id} (function not defined)")
    assert not missing, "cited tests not found:\n" + "\n".join(missing)
