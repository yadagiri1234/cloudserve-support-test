"""Requirement 23.4: docs/ATTRIBUTION.md must exist and contain real content."""
from pathlib import Path

ATTRIBUTION_PATH = Path(__file__).resolve().parent.parent / "docs" / "ATTRIBUTION.md"


def check_attribution(path: Path) -> list[str]:
    """Return a list of problems; empty when the file has non-blank, non-heading content."""
    path = Path(path)
    if not path.is_file():
        return [f"{path} is missing"]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return [f"{path} is empty"]
    for line in text.splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            return []
    return [f"{path} has no non-blank, non-heading content"]


def test_attribution_file_has_content():
    problems = check_attribution(ATTRIBUTION_PATH)
    assert not problems, "; ".join(problems)


def test_check_missing(tmp_path):
    assert check_attribution(tmp_path / "nope.md")


def test_check_empty(tmp_path):
    p = tmp_path / "a.md"
    p.write_text("", encoding="utf-8")
    assert check_attribution(p)


def test_check_whitespace_only(tmp_path):
    p = tmp_path / "a.md"
    p.write_text("  \n\t\n\n", encoding="utf-8")
    assert check_attribution(p)


def test_check_headings_only(tmp_path):
    p = tmp_path / "a.md"
    p.write_text("# Title\n\n## Libraries\n  ### Sub\n", encoding="utf-8")
    assert check_attribution(p)


def test_check_valid(tmp_path):
    p = tmp_path / "a.md"
    p.write_text("# Title\n\n- chromadb, Apache-2.0\n", encoding="utf-8")
    assert check_attribution(p) == []
