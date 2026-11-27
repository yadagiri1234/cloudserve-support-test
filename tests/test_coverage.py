"""Traceability and coverage checks (Requirements 18.1, 18.2, 20.2, 20.3, 20.4).

Parses ``docs/traceability.md`` and checks that
* each acceptance criterion A1-A12 maps to at least one existing test function, and
* each requirement identifier used in code appears in the traceability table.
"""
from __future__ import annotations

import ast
import fnmatch
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
TRACE = REPO / "docs" / "traceability.md"
TESTS = REPO / "tests"
CODE_DIRS = ("src", "evaluation", "scripts")

# <requirement>.<criterion> strings, as stored in the requirement_ids field.
_ID_RE = re.compile(r"^\d{1,2}\.\d{1,2}$")


def _trace_text() -> str:
    return TRACE.read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert match, f"section {heading!r} missing from docs/traceability.md"
    return match.group(1)


def _test_functions() -> dict[str, set[str]]:
    """Map test file name -> names of test functions defined in it (any depth)."""
    found: dict[str, set[str]] = {}
    for path in TESTS.rglob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        found[path.relative_to(REPO).as_posix()] = {
            n.name for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
        }
    return found


def _acceptance_rows() -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    for line in _section(_trace_text(), "2. Acceptance criteria").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"A(?:[1-9]|1[0-2])", cells[0]):
            rows[cells[0]] = re.findall(r"`([^`]+)`", cells[-1])
    return rows


def _code_requirement_ids() -> dict[str, set[str]]:
    """Identifiers found in ``requirement_ids=[...]`` literals and ``FR-nn`` mentions."""
    found: dict[str, set[str]] = {}
    for directory in CODE_DIRS:
        for path in (REPO / directory).rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
            rel = path.relative_to(REPO).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.keyword) and node.arg == "requirement_ids":
                    value = node.value
                elif isinstance(node, ast.Assign) and any(
                        isinstance(t, ast.Name) and "requirement_ids" in t.id.lower()
                        for t in node.targets):
                    value = node.value
                else:
                    continue
                for const in ast.walk(value):
                    if isinstance(const, ast.Constant) and isinstance(const.value, str) \
                            and _ID_RE.match(const.value):
                        found.setdefault(const.value, set()).add(rel)
    return found


def test_all_twelve_acceptance_criteria_are_in_the_table():
    assert sorted(_acceptance_rows(), key=lambda k: int(k[1:])) == [f"A{i}" for i in range(1, 13)]


@pytest.mark.parametrize("criterion", [f"A{i}" for i in range(1, 13)])
def test_each_acceptance_criterion_maps_to_an_existing_test(criterion):
    refs = _acceptance_rows()[criterion]
    assert refs, f"{criterion} lists no tests in docs/traceability.md"
    functions = _test_functions()
    for ref in refs:
        file_part, _, name_part = ref.partition("::")
        assert name_part, f"{criterion}: reference {ref!r} has no test name"
        assert file_part in functions, f"{criterion}: test file {file_part} does not exist"
        matches = fnmatch.filter(sorted(functions[file_part]), name_part)
        assert matches, f"{criterion}: no test in {file_part} matches {name_part}"


def test_code_requirement_ids_are_found():
    assert _code_requirement_ids(), "expected requirement_ids literals in src/"


def test_every_code_requirement_id_appears_in_traceability_table():
    table = _section(_trace_text(), "3. Requirement identifiers used in code")
    listed = set(re.findall(r"^\|\s*`(\d{1,2}\.\d{1,2})`\s*\|", table, re.M))
    missing = {i: sorted(files) for i, files in _code_requirement_ids().items() if i not in listed}
    assert not missing, f"requirement identifiers used in code but missing from docs/traceability.md: {missing}"
