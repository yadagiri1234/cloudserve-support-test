"""Fixture-archive tests for the submission Archive_Checker (Requirement 37).

Archives are built in tmp_path. Key-shaped strings are assembled at runtime from
fragments so the repository secret scan stays clean.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from evaluation import check_submission as cs

GOOD_NAME = "JaneDoe_Capstone_Submission.zip"

# Built from fragments: no contiguous key-shaped literal appears in this file.
SECRET_VALUE = "sk-" + "or-" + "v1-" + "Zx9Qw8Er7Ty6Ui5Op4As3Df2"


def good_entries() -> dict[str, str]:
    files = {
        "01_Video/JaneDoe_Capstone_Video.mp4": "video",
        "02_Report/JaneDoe_Capstone_Report.pdf": "report",
        "03_Workbooks/JaneDoe_Effort_Log.pdf": "log",
        "04_Source_Code/README.md": "# readme",
        "04_Source_Code/requirements.txt": "pytest",
        "04_Source_Code/src/app.py": "x = 1",
        "04_Source_Code/prompts/p.md": "prompt",
        "04_Source_Code/tests/test_a.py": "def test(): pass",
        "04_Source_Code/evaluation/h.py": "y = 2",
        "04_Source_Code/docs/d.md": "docs",
        "04_Source_Code/data/t.json": "{}",
        "04_Source_Code/.github/workflows/.gitkeep": "",
        "04_Source_Code/.env.example": "OPENROUTER_API_KEY=your-openrouter-key-here\n",
    }
    for i in range(1, cs.WORKBOOK_COUNT + 1):
        files[f"03_Workbooks/Stage_{i}.docx"] = "wb"
    return files


def build(tmp_path: Path, files: dict[str, str], name: str = GOOD_NAME) -> Path:
    path = tmp_path / name
    with zipfile.ZipFile(path, "w") as zf:
        for entry, text in files.items():
            zf.writestr(entry, text)
    return path


def run(path: Path, capsys) -> tuple[int, str]:
    code = cs.main(["--archive", str(path)])
    cap = capsys.readouterr()
    return code, cap.out + cap.err


def checks_of(out: str) -> set[str]:
    return {line.split(":")[0].replace("FAIL ", "") for line in out.splitlines()
            if line.startswith("FAIL ")}


def test_passing_archive_exits_zero(tmp_path, capsys):
    code, out = run(build(tmp_path, good_entries()), capsys)
    assert code == 0, out
    assert "FAIL" not in out


# --- archive name (37.1) ---------------------------------------------------

def test_archive_name_passes():
    assert cs.check_archive_name(GOOD_NAME) == []


def test_bad_archive_name_fails(tmp_path, capsys):
    path = build(tmp_path, good_entries(), name="submission.zip")
    code, out = run(path, capsys)
    assert code == 1
    assert checks_of(out) == {cs.CHECK_NAME}
    assert "submission.zip" in out


# --- top-level folders (37.2) ---------------------------------------------

def test_top_level_folders_pass():
    assert cs.check_top_level_folders(list(good_entries())) == []


def test_missing_and_extra_top_level_folder_fail(tmp_path, capsys):
    files = {k: v for k, v in good_entries().items() if not k.startswith("01_Video/")}
    files["extra/file.txt"] = "x"
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert cs.CHECK_TOP in checks_of(out)
    assert "01_Video/ (missing)" in out
    assert "extra/" in out


# --- 04_Source_Code layout (37.3) -----------------------------------------

def test_source_layout_passes():
    assert cs.check_source_code_layout(list(good_entries())) == []


def test_source_layout_missing_entry_fails(tmp_path, capsys):
    files = {k: v for k, v in good_entries().items()
             if not k.startswith("04_Source_Code/prompts/")}
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert cs.CHECK_LAYOUT in checks_of(out)
    assert "04_Source_Code/prompts (missing)" in out


def test_missing_env_example_fails_naming_the_path(tmp_path, capsys):
    files = good_entries()
    del files["04_Source_Code/.env.example"]
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert checks_of(out) == {cs.CHECK_LAYOUT}
    assert "04_Source_Code/.env.example (missing)" in out


def test_env_example_with_placeholders_is_allowed_but_other_files_are_not(tmp_path, capsys):
    assert cs.check_forbidden_and_secrets(
        ["04_Source_Code/.env.example"],
        {"04_Source_Code/.env.example": "OPENROUTER_API_KEY=your-openrouter-key-here\n"},
    ) == []
    files = good_entries()
    files["04_Source_Code/src/leak.py"] = "api_key = " + "your-" + "openrouter-key-here\n"
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert "04_Source_Code/src/leak.py:1" in out


def test_env_example_with_a_real_looking_key_fails(tmp_path, capsys):
    files = good_entries()
    files["04_Source_Code/.env.example"] = f"OPENROUTER_API_KEY={SECRET_VALUE}\n"
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert "04_Source_Code/.env.example:1" in out
    assert SECRET_VALUE not in out

# --- forbidden content and secrets (37.4, 37.8) ---------------------------

def test_forbidden_and_secrets_pass():
    entries = list(good_entries())
    assert cs.check_forbidden_and_secrets(entries, good_entries()) == []


@pytest.mark.parametrize("extra", [
    "04_Source_Code/.env",
    "04_Source_Code/.env.local",
    "04_Source_Code/storage/chroma/x.bin",
    "04_Source_Code/.venv/lib/x.py",
])
def test_forbidden_paths_fail(tmp_path, capsys, extra):
    files = good_entries()
    files[extra] = "data"
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert cs.CHECK_FORBIDDEN in checks_of(out)
    assert extra in out


def test_secret_fails_names_path_and_never_prints_value(tmp_path, capsys):
    files = good_entries()
    files["04_Source_Code/src/leak.py"] = f'KEY = "{SECRET_VALUE}"\n'
    code, out = run(build(tmp_path, files), capsys)
    assert code == 1
    assert cs.CHECK_SECRET in checks_of(out)
    assert "04_Source_Code/src/leak.py:1" in out
    assert SECRET_VALUE not in out
    assert SECRET_VALUE[:12] not in out


def test_secret_value_absent_from_finding_strings():
    findings = cs.check_forbidden_and_secrets(
        ["a.py"], {"a.py": f"token = {SECRET_VALUE}\n"})
    assert findings
    assert all(SECRET_VALUE not in str(f) for f in findings)


# --- unreadable archive input (37.9) ---------------------------------------

def _forbid_zip_open(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("archive opened before validation")
    monkeypatch.setattr(cs.zipfile, "ZipFile", boom)


def test_missing_path_exits_nonzero_naming_path(tmp_path, capsys, monkeypatch):
    _forbid_zip_open(monkeypatch)
    missing = tmp_path / "nope.zip"
    code, out = run(missing, capsys)
    assert code != 0
    assert str(missing) in out


def test_non_zip_exits_nonzero_naming_path(tmp_path, capsys, monkeypatch):
    _forbid_zip_open(monkeypatch)
    bogus = tmp_path / GOOD_NAME
    bogus.write_text("this is not a zip", encoding="utf-8")
    code, out = run(bogus, capsys)
    assert code != 0
    assert str(bogus) in out
    assert "FAIL" not in out
