"""Consistency checks for the generated Stage 1-3 workbook drafts.

Validates: Requirements 28.7, 29.3, 29.4, 29.7, 30.6
"""

from __future__ import annotations

import ast
import fnmatch
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "docs" / "submission"
STAGE1 = SUBMISSION / "stage_1_discovery.md"
PRD = SUBMISSION / "stage_2_prd_v1.md"
LIBRARY = SUBMISSION / "stage_3_prompt_library.md"
FINDINGS = ROOT / "docs" / "evidence" / "findings.json"
REGISTER = ROOT / "prompts" / "REGISTER.md"

NO_EVIDENCE = "NO EVIDENCE - user to justify or remove"
EV_RE = re.compile(r"\bEV-\d+\b")


# --------------------------------------------------------------------------- helpers
def collect_evidence_ids(findings) -> set[str]:
    """Every Evidence_ID defined anywhere in a parsed Findings_File."""
    found: set[str] = set()

    def walk(node) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "evidence_id" and isinstance(value, str):
                    found.add(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(findings)
    return found


def undefined_evidence_ids(text: str, findings) -> list[str]:
    """Evidence_IDs cited in ``text`` that the findings do not define."""
    known = collect_evidence_ids(findings)
    return sorted(set(EV_RE.findall(text)) - known)


def linked_prompt_files(text: str) -> list[str]:
    return sorted(set(re.findall(r"prompts/[\w./-]+\.md", text)))


def missing_prompt_files(text: str, root: Path) -> list[str]:
    return [p for p in linked_prompt_files(text) if not (root / p).is_file()]


def traceability_rows(text: str) -> list[list[str]]:
    """Cells of each requirement row in the Traceability_Chain table."""
    section = text.split("## Traceability chain", 1)[1]
    rows = []
    for line in section.splitlines():
        line = line.strip()
        if line.startswith("## "):
            break
        if re.match(r"\|\s*(N?FR|NFR)-\d+\s*\|", line):
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def register_prompt_ids(register_text: str) -> set[str]:
    return set(re.findall(r"\bPR-\d+ v\d+\.\d+\b", register_text))


def defined_test_functions(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return [n for n in names if n.startswith("test")]


def traceability_problems(text: str, register_text: str, root: Path) -> list[str]:
    """Unresolvable prompt ids, source modules and test identifiers in the chain."""
    problems: list[str] = []
    prompt_ids = register_prompt_ids(register_text)
    for cells in traceability_rows(text):
        req, _evidence, prompt, modules, tests = cells[:5]
        if prompt.lower() != "none":
            for pid in re.findall(r"PR-\d+ v\d+\.\d+", prompt):
                if pid not in prompt_ids:
                    problems.append(f"{req}: prompt {pid} not in REGISTER.md")
        for module in [m.strip() for m in modules.split(",") if m.strip() and m.strip().lower() != "none"]:
            if not (root / module).exists():
                problems.append(f"{req}: source module {module} does not exist")
        for ident in [t.strip() for t in tests.split(",") if t.strip() and t.strip().lower() != "none"]:
            file_part, _, pattern = ident.partition("::")
            test_file = root / file_part
            if not test_file.exists():
                problems.append(f"{req}: test file {file_part} does not exist")
            elif not pattern:
                continue  # whole file or directory cited
            elif not test_file.is_file() or not fnmatch.filter(defined_test_functions(test_file), pattern):
                problems.append(f"{req}: no test function matches {ident}")
    return problems


def no_evidence_problems(text: str) -> list[str]:
    """Requirement rows with no Evidence_ID must carry the NO EVIDENCE marker (and vice versa)."""
    problems = []
    for line in text.splitlines():
        m = re.match(r"\s*\|\s*((?:N?FR)-\d+)\s*\|", line)
        if not m:
            continue
        has_id = bool(EV_RE.search(line))
        has_marker = NO_EVIDENCE in line
        if not has_id and not has_marker:
            problems.append(f"{m.group(1)}: no Evidence_ID and no marker")
        if has_id and has_marker:
            problems.append(f"{m.group(1)}: has Evidence_ID and marker")
    return problems


# --------------------------------------------------------------------------- fixtures
@pytest.fixture(scope="module")
def findings():
    return json.loads(FINDINGS.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- committed drafts
def test_findings_define_evidence_ids(findings):
    assert len(collect_evidence_ids(findings)) > 10


def test_stage1_cites_only_known_evidence_ids(findings):
    text = STAGE1.read_text(encoding="utf-8")
    assert EV_RE.search(text)
    assert undefined_evidence_ids(text, findings) == []


def test_prd_cites_only_known_evidence_ids(findings):
    text = PRD.read_text(encoding="utf-8")
    assert EV_RE.search(text)
    assert undefined_evidence_ids(text, findings) == []


def test_library_links_only_existing_prompt_files():
    text = LIBRARY.read_text(encoding="utf-8")
    assert linked_prompt_files(text)
    assert missing_prompt_files(text, ROOT) == []


def test_prd_traceability_chain_resolves():
    text = PRD.read_text(encoding="utf-8")
    assert traceability_rows(text)
    problems = traceability_problems(text, REGISTER.read_text(encoding="utf-8"), ROOT)
    assert problems == []


def test_prd_marks_requirements_without_evidence():
    text = PRD.read_text(encoding="utf-8")
    assert NO_EVIDENCE in text
    assert no_evidence_problems(text) == []


# --------------------------------------------------------------------------- synthetic negatives
FINDINGS_STUB = {"statistics": [{"evidence_id": "EV-001"}], "interview_claims": [{"evidence_id": "EV-002"}]}


def test_undefined_evidence_id_is_reported():
    assert undefined_evidence_ids("cites EV-001, EV-002 and EV-999", FINDINGS_STUB) == ["EV-999"]


def test_known_evidence_ids_pass():
    assert undefined_evidence_ids("cites EV-001 and EV-002", FINDINGS_STUB) == []


def test_missing_prompt_file_is_reported(tmp_path):
    (tmp_path / "prompts" / "build").mkdir(parents=True)
    (tmp_path / "prompts" / "build" / "PR-01_a.md").write_text("x")
    text = "[a](prompts/build/PR-01_a.md) [b](prompts/build/PR-02_b.md)"
    assert missing_prompt_files(text, tmp_path) == ["prompts/build/PR-02_b.md"]


def test_traceability_negative_cases(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "real.py").write_text("")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text("def test_a1_ok():\n    pass\n")
    register = "| prompts/build/PR-01_a.md | PR-01 v1.0 | p | 1.1 |"
    table = (
        "## Traceability chain\n"
        "| Requirement | Evidence_IDs | Prompt identifier | Source module | Test identifier |\n"
        "|---|---|---|---|---|\n"
        "| FR-01 | EV-001 | PR-01 v1.0 | src/real.py | tests/test_x.py::test_a1_* |\n"
        "| FR-02 | EV-001 | PR-09 v1.0 | src/gone.py | tests/test_x.py::test_zz_* |\n"
    )
    problems = traceability_problems(table, register, tmp_path)
    assert len(problems) == 3
    assert all(p.startswith("FR-02") for p in problems)


def test_row_without_evidence_or_marker_is_reported():
    good = f"| FR-01 | name | p | {NO_EVIDENCE} | x |"
    cited = "| FR-02 | name | p | EV-001 (source: findings.json) | x |"
    bad = "| FR-03 | name | p | nothing | x |"
    assert no_evidence_problems("\n".join([good, cited])) == []
    assert no_evidence_problems(bad) == ["FR-03: no Evidence_ID and no marker"]
