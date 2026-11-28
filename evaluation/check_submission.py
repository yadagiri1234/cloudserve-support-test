"""Submission archive checker (Requirement 37).

Usage: python -m evaluation.check_submission --archive <path>

The check functions are pure: they take entry names and text, not archives.
Findings carry the check name and offending path, never a matched secret value.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

from scripts.repo_scan import forbidden_tracked, scan_content

NAME_PATTERN = re.compile(r"^[A-Z][a-z]+[A-Z][A-Za-z]*_Capstone_Submission\.zip$")
_PERSON = r"[A-Z][a-z]+[A-Z][A-Za-z]*"
VIDEO_PATTERN = re.compile(rf"^{_PERSON}_Capstone_Video\.mp4$")
REPORT_PATTERN = re.compile(rf"^{_PERSON}_Capstone_Report\.pdf$")
EFFORT_LOG_PATTERN = re.compile(rf"^{_PERSON}_Effort_Log\.pdf$")

REQUIRED_TOP_FOLDERS = ["01_Video", "02_Report", "03_Workbooks", "04_Source_Code"]
SOURCE_CODE_DIR = "04_Source_Code"
REQUIRED_SOURCE_ENTRIES = [
    "README.md", "requirements.txt", "src", "prompts", "tests",
    "evaluation", "docs", "data", ".github/workflows", ".env.example",
]
WORKBOOK_COUNT = 5
MAX_SCAN_BYTES = 2 * 1024 * 1024

CHECK_NAME = "archive-name"
CHECK_TOP = "top-level-folders"
CHECK_LAYOUT = "source-code-layout"
CHECK_FORBIDDEN = "forbidden-content"
CHECK_SECRET = "secret-scan"
CHECK_FILES = "required-file-patterns"


@dataclass(frozen=True)
class CheckFinding:
    check: str
    path: str

    def __str__(self) -> str:
        return f"FAIL {self.check}: {self.path}"


def _norm(entries: list[str]) -> list[str]:
    out = []
    for e in entries:
        n = e.replace("\\", "/").lstrip("/")
        while n.startswith("./"):
            n = n[2:]
        if n:
            out.append(n)
    return out


def _files(entries: list[str]) -> list[str]:
    return [e for e in _norm(entries) if not e.endswith("/")]


def check_archive_name(name: str) -> list[CheckFinding]:
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    return [] if NAME_PATTERN.match(base) else [CheckFinding(CHECK_NAME, base)]


def check_top_level_folders(entries: list[str]) -> list[CheckFinding]:
    norm = _norm(entries)
    present: dict[str, bool] = {}  # top name -> is a folder (has children or trailing slash)
    for e in norm:
        top, sep, _ = e.partition("/")
        present[top] = present.get(top, False) or bool(sep)
    findings = [CheckFinding(CHECK_TOP, f"{r}/ (missing)") for r in REQUIRED_TOP_FOLDERS
                if not present.get(r)]
    for top in sorted(present):
        if top not in REQUIRED_TOP_FOLDERS:
            findings.append(CheckFinding(CHECK_TOP, top + ("/" if present[top] else "")))
    return findings


def check_source_code_layout(entries: list[str]) -> list[CheckFinding]:
    prefix = SOURCE_CODE_DIR + "/"
    rel = [e[len(prefix):] for e in _norm(entries) if e.startswith(prefix) and e != prefix]
    findings = []
    for req in REQUIRED_SOURCE_ENTRIES:
        if req in ("README.md", "requirements.txt", ".env.example"):
            ok = req in rel
        else:
            ok = any(r.startswith(req + "/") for r in rel)
        if not ok:
            findings.append(CheckFinding(CHECK_LAYOUT, f"{prefix}{req} (missing)"))
    return findings


def _source_relative(path: str) -> str:
    prefix = SOURCE_CODE_DIR + "/"
    return path[len(prefix):] if path.startswith(prefix) else path


def check_forbidden_and_secrets(entries: list[str],
                                texts: dict[str, str] | None = None) -> list[CheckFinding]:
    """Flag .env files, storage/ content, .venv content, and key-shaped strings.

    The path rule is repo_scan.forbidden_tracked, applied to each entry relative to
    04_Source_Code and to the whole entry; .venv is added for the archive.
    """
    findings: list[CheckFinding] = []
    files = _files(entries)
    seen: set[str] = set()
    for p in files:
        rel = _source_relative(p)
        parts = rel.split("/")
        bad = bool(forbidden_tracked([rel]) or forbidden_tracked([p])) \
            or ".venv" in parts or "storage" in parts[:1]
        if bad and p not in seen:
            seen.add(p)
            findings.append(CheckFinding(CHECK_FORBIDDEN, p))
    for path, text in (texts or {}).items():
        norm = path.replace("\\", "/")
        # Placeholders (your-...-here) are allowed only in the committed .env.example.
        allow = _source_relative(norm) == ".env.example"
        for f in scan_content(text, allow, norm):
            findings.append(CheckFinding(CHECK_SECRET, f"{norm}:{f.line} ({f.pattern})"))
    return findings


def check_required_file_patterns(entries: list[str]) -> list[CheckFinding]:
    files = _files(entries)
    findings: list[CheckFinding] = []

    def under(folder: str) -> list[str]:
        return [f for f in files if f.startswith(folder + "/")]

    def base(p: str) -> str:
        return p.rsplit("/", 1)[-1]

    video = under("01_Video")
    if not video:
        findings.append(CheckFinding(CHECK_FILES, "01_Video/ (no files)"))
    for p in video:
        if not VIDEO_PATTERN.match(base(p)) and not base(p).lower().endswith(".txt"):
            findings.append(CheckFinding(CHECK_FILES, p))

    report = under("02_Report")
    if not report:
        findings.append(CheckFinding(CHECK_FILES, "02_Report/ (no files)"))
    for p in report:
        if not REPORT_PATTERN.match(base(p)):
            findings.append(CheckFinding(CHECK_FILES, p))

    wb = under("03_Workbooks")
    if not wb:
        findings.append(CheckFinding(CHECK_FILES, "03_Workbooks/ (no files)"))
    else:
        logs = [p for p in wb if EFFORT_LOG_PATTERN.match(base(p))]
        if not logs:
            findings.append(CheckFinding(CHECK_FILES, "03_Workbooks/FirstnameLastname_Effort_Log.pdf (missing)"))
        for p in wb:
            if "effort_log" in base(p).lower() and p not in logs:
                findings.append(CheckFinding(CHECK_FILES, p))
        others = [p for p in wb if p not in logs and "effort_log" not in base(p).lower()]
        if len(others) < WORKBOOK_COUNT:
            findings.append(CheckFinding(
                CHECK_FILES, f"03_Workbooks/ ({len(others)} of {WORKBOOK_COUNT} workbooks)"))
    return findings


def run_checks(archive_name: str, entries: list[str],
               texts: dict[str, str] | None = None) -> list[CheckFinding]:
    return [
        *check_archive_name(archive_name),
        *check_top_level_folders(entries),
        *check_source_code_layout(entries),
        *check_forbidden_and_secrets(entries, texts),
        *check_required_file_patterns(entries),
    ]


def _read_texts(zf: zipfile.ZipFile) -> dict[str, str]:
    texts: dict[str, str] = {}
    for info in zf.infolist():
        if info.is_dir() or info.file_size > MAX_SCAN_BYTES:
            continue
        raw = zf.read(info)
        if b"\0" in raw[:8192]:
            continue
        texts[info.filename] = raw.decode("utf-8", "replace")
    return texts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evaluation.check_submission")
    parser.add_argument("--archive", required=True, help="path to the submission ZIP")
    args = parser.parse_args(argv)
    path = Path(args.archive)
    if not path.is_file():
        print(f"ERROR: archive path does not exist or is not a file: {path}", file=sys.stderr)
        return 2
    if not zipfile.is_zipfile(path):
        print(f"ERROR: archive is not a ZIP file: {path}", file=sys.stderr)
        return 2
    try:
        with zipfile.ZipFile(path) as zf:
            entries = [i.filename for i in zf.infolist()]
            texts = _read_texts(zf)
    except (zipfile.BadZipFile, OSError) as exc:
        print(f"ERROR: archive could not be read: {path} ({type(exc).__name__})", file=sys.stderr)
        return 2
    findings = run_checks(path.name, entries, texts)
    for f in findings:
        print(f)
    if findings:
        print(f"{len(findings)} finding(s)", file=sys.stderr)
        return 1
    print("check_submission: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
