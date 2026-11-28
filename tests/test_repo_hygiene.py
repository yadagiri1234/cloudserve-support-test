"""Repository hygiene tests (Requirements 18.8, 22.1-22.8).

allow_placeholders rule: the documented placeholder marker ``your-...-here`` is
accepted only in README.md and files under docs/ (the git-backed scanner passes
allow_placeholders=True for those paths). Everywhere else, including source,
tests and data, the marker is flagged like any other key-shaped value.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import repo_scan as rs  # noqa: E402

# Synthetic key-shaped strings are built at runtime so this file itself is clean.
FAKE_OR = "sk-or-" + "v1-" + "a1b2c3d4e5f6a7b8c9d0"
FAKE_GSK = "gsk_" + "A1b2C3d4E5f6G7h8I9j0K1"
FAKE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
FAKE_PEM = "-----BEGIN " + "RSA PRIVATE KEY-----"
FAKE_ASSIGN = "pass" + "word = " + '"' + "x9y8z7w6v5u4t3s2r1q0p9" + '"'
PLACEHOLDER_LINE = "OPENROUTER_API_KEY=" + "sk-or-" + "your-openrouter-key-" + "here"


# ---------------------------------------------------------------- pure unit cases

@pytest.mark.parametrize("text, pattern", [
    (f"key = {FAKE_OR}", "openrouter-key"),
    (f"x {FAKE_GSK}", "groq-key"),
    (f"id {FAKE_AWS}", "aws-access-key-id"),
    (FAKE_PEM, "pem-private-key-header"),
    (FAKE_ASSIGN, "credential-assignment"),
])
def test_scan_content_flags_key_shaped_strings(text, pattern):
    found = rs.scan_content(text, path="f.py")
    assert pattern in {f.pattern for f in found}
    assert all(f.line == 1 and f.path == "f.py" for f in found)


def test_scan_content_reports_line_and_never_the_value():
    found = rs.scan_content("ok\n" + f"k = {FAKE_OR}\n")
    assert found and found[0].line == 2
    assert FAKE_OR not in str(found[0])


def test_scan_content_clean_text_has_no_findings():
    assert rs.scan_content("def f():\n    return 1\n") == []


def test_placeholder_flagged_unless_allowed():
    assert rs.scan_content(PLACEHOLDER_LINE, allow_placeholders=False)
    assert rs.scan_content(PLACEHOLDER_LINE, allow_placeholders=True) == []


def test_allow_placeholders_does_not_hide_real_keys():
    assert rs.scan_content(f"k = {FAKE_OR}", allow_placeholders=True)


def test_placeholder_rule_is_readme_and_docs_only():
    assert rs._placeholders_allowed("README.md")
    assert rs._placeholders_allowed("docs/guide.md")
    assert rs._placeholders_allowed(".env.example")
    for p in ("src/config.py", "tests/test_x.py", "data/a.json", "docs_extra/a.md",
              "sub/README.md", "sub/.env.example", ".github/workflows/ci.yml"):
        assert not rs._placeholders_allowed(p), p


@pytest.mark.parametrize("path", [
    ".env", ".env.local", "sub/.env", "sub/.env.production", "sub/.env.example.bak",
    "storage/decisions.db", "storage/chroma/x.bin",
])
def test_forbidden_tracked_flags(path):
    assert rs.forbidden_tracked([path]) == [path]


def test_forbidden_tracked_allows_normal_files():
    assert rs.forbidden_tracked(["README.md", "src/config.py", "data/a.json",
                                 "src/environment.py", ".env.example"]) == []


def test_oversize_data_files():
    sizes = {
        "data/big.json": rs.MAX_DATA_FILE_BYTES + 1,
        "data/edge.json": rs.MAX_DATA_FILE_BYTES,
        "data/small.json": 10,
        "src/huge.py": rs.MAX_DATA_FILE_BYTES * 5,
    }
    assert rs.oversize_data_files(sizes) == ["data/big.json"]


def test_missing_top_level():
    assert rs.missing_top_level(set(rs.REQUIRED_TOP_LEVEL)) == []
    assert rs.missing_top_level(set(rs.REQUIRED_TOP_LEVEL) - {"docs"}) == ["docs"]
    assert set(rs.missing_top_level(set())) == set(rs.REQUIRED_TOP_LEVEL)
    assert len(rs.REQUIRED_TOP_LEVEL) == 10
    assert ".env.example" in rs.REQUIRED_TOP_LEVEL
    assert rs.missing_top_level(set(rs.REQUIRED_TOP_LEVEL) - {".env.example"}) == [".env.example"]


def test_gitignore_missing(tmp_path):
    assert set(rs.gitignore_missing(tmp_path)) == {".env", "storage"}
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    assert rs.gitignore_missing(tmp_path) == ["storage"]
    (tmp_path / ".gitignore").write_text(".env\nstorage/\n", encoding="utf-8")
    assert rs.gitignore_missing(tmp_path) == []


# ---------------------------------------------------------------- live repo checks

@pytest.fixture(scope="module")
def tracked() -> list[str]:
    return [p.as_posix() for p in rs.tracked_files(ROOT)]


def test_no_secrets_in_tracked_files():
    findings = rs.scan_tracked_files(ROOT)
    assert findings == [], "\n".join(map(str, findings))


def test_no_secrets_in_git_history():
    findings = rs.scan_history(ROOT)
    assert findings == [], "\n".join(map(str, findings))


def test_no_env_or_storage_tracked(tracked):
    assert rs.forbidden_tracked(tracked) == []


def test_gitignore_lists_env_and_storage():
    assert rs.gitignore_missing(ROOT) == []


def test_tracked_data_files_within_1mb(tracked):
    sizes = {p: (ROOT / p).stat().st_size for p in tracked if (ROOT / p).is_file()}
    assert rs.oversize_data_files(sizes) == []


def test_required_top_level_entries_present():
    present = {r for r in rs.REQUIRED_TOP_LEVEL if (ROOT / r).exists()}
    assert rs.missing_top_level(present) == []
