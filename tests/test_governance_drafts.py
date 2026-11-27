"""Risk register control checks for the governance drafts.

Validates: Requirements 33.9
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest

from evaluation.drafts import governance
from evaluation.drafts.governance import (
    CONTROL_CHECKS,
    MissingControlError,
    build_control_index,
    generate_risk_register,
    main,
    mapped_controls,
)

ROOT = Path(__file__).resolve().parents[1]
RISK_DOC = ROOT / "docs" / "submission" / "risk_register.md"


def _copy_repo_subset(dest: Path) -> None:
    """Copy every file a control check reads into ``dest``."""
    files = {rel for _, checks in CONTROL_CHECKS.values() for rel, _ in checks}
    for rel in files:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, target)


@pytest.fixture
def repo_missing_pii(tmp_path: Path) -> Path:
    """A stub repository whose src/pii.py lacks detect_pii (control pii_guardrail)."""
    _copy_repo_subset(tmp_path)
    pii = tmp_path / "src" / "pii.py"
    pii.write_text("# stub without the detector\n", encoding="utf-8")
    return tmp_path


# ------------------------------------------------------------------ passing case: real repo
def test_real_repository_has_every_mapped_control():
    index = build_control_index(ROOT)
    assert set(mapped_controls()) <= index


def test_generate_risk_register_succeeds_on_real_repository():
    body = generate_risk_register(build_control_index(ROOT))
    for rid in governance.RISK_CONTROL_MAP:
        assert rid in body


def test_risk_register_draft_controls_resolve_to_real_files_and_symbols():
    text = RISK_DOC.read_text(encoding="utf-8")
    index = build_control_index(ROOT)

    named = set(re.findall(r"`([a-z][a-z0-9_]*)`:", text)) & set(CONTROL_CHECKS)
    assert named == set(mapped_controls()), "draft does not name every mapped control"
    assert named <= index

    # every file path named in the draft exists in the repository
    paths = set(re.findall(r"`((?:src|prompts|evaluation)/[\w./]+)`", text))
    assert paths
    for rel in paths:
        assert (ROOT / rel).is_file(), f"risk register names missing file {rel}"


# ------------------------------------------------------------------ failing case: fixture
def test_missing_control_raises_naming_the_control(repo_missing_pii: Path):
    index = build_control_index(repo_missing_pii)
    assert "pii_guardrail" not in index
    with pytest.raises(MissingControlError) as exc:
        generate_risk_register(index)
    assert exc.value.missing == ["pii_guardrail"]
    assert "pii_guardrail" in str(exc.value)


def test_missing_register_entry_is_detected(tmp_path: Path):
    _copy_repo_subset(tmp_path)
    reg = tmp_path / "prompts" / "REGISTER.md"
    reg.write_text("no prompt entries here\n", encoding="utf-8")
    with pytest.raises(MissingControlError) as exc:
        generate_risk_register(build_control_index(tmp_path))
    assert "instruction_integrity_guardrail" in exc.value.missing


def test_cli_exits_nonzero_naming_missing_control(repo_missing_pii: Path, tmp_path: Path, capsys):
    out = tmp_path / "out"
    code = main(["--root", str(repo_missing_pii), "--output", str(out)])
    assert code != 0
    assert "pii_guardrail" in capsys.readouterr().err
    assert not (out / "risk_register.md").exists()
