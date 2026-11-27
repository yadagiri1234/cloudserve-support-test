"""Stage 5 (PRD revision log) draft generator (Requirements 26, 32).

    python -m evaluation.drafts.stage5_revision_log [--prd-file PATH] [--requirements-file PATH] [--output DIR]

Writes ``stage_5_prd_revision_log.md`` through ``write_draft``. The changes table has one row per
requirement identifier (``FR-nn``) of the PRD draft. The one-line description of the textual
change is derived from ``git log -p`` of the PRD draft and of ``requirements.md``. When git is
unavailable, or either file is not tracked, the description stays empty and a note names the cause.
What was wrong, the failed assumption, the trigger and the decision are always ``TODO(user)``.
The reflection answers are blank. Nothing is written as an outcome, lesson or reason.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import warnings
from pathlib import Path
from typing import Mapping

from evaluation.drafts.common import contains_schedule_content, todo, write_draft

ROOT = Path(__file__).resolve().parents[2]
SPEC_NAME = "cloudserve-support-triage-system"
OUTPUT_NAME = "stage_5_prd_revision_log.md"
PRD_RELATIVE = Path("docs") / "submission" / "stage_2_prd_v1.md"

_FR_ROW = re.compile(r"^\|\s*(FR-\d+)\s*\|", re.MULTILINE)
_REQ_HEADER = re.compile(r"###\s+Requirement\s+(\d+):")
_COMMIT_MARK = "@@COMMIT "

CHANGE_HEADER = ["Requirement ID", "Textual change (from git history)", "What was wrong",
                 "Failed assumption", "Trigger", "Decision"]
REFLECTION_QUESTIONS = (
    "What did you most misunderstand about the problem when you wrote version one?",
    "Which piece of discovery work would have caught it earlier?",
    "What would you do differently if you started this project again on Monday?",
    "What is still uncertain, and what would you need to resolve it?",
)


# ---------------------------------------------------------------- identifiers

def requirement_identifiers(prd_draft_text: str, requirements_text: str = "") -> list[str]:
    """``FR-nn`` identifiers of the PRD draft's requirement table, in order, without repeats.

    Falls back to the requirement numbers 1 to 25 found in ``requirements.md`` when the PRD
    draft holds no ``FR-nn`` row.
    """
    ids: list[str] = []
    for m in _FR_ROW.finditer(prd_draft_text):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    if ids:
        return ids
    nums = sorted({int(n) for n in _REQ_HEADER.findall(requirements_text) if int(n) <= 25})
    return [f"FR-{n:02d}" for n in nums]


# ---------------------------------------------------------------- git

class GitUnavailable(Exception):
    """Git history cannot be used; the message names the cause."""


def _git(args: list[str], cwd: Path) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, timeout=60,
                           encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise GitUnavailable("the git executable was not found") from None
    except (OSError, subprocess.SubprocessError) as exc:
        raise GitUnavailable(f"git could not be run ({type(exc).__name__})") from None
    if r.returncode != 0:
        raise GitUnavailable((r.stderr or r.stdout).strip().splitlines()[0] if (r.stderr or r.stdout).strip()
                             else f"git exited with status {r.returncode}")
    return r.stdout


def git_is_available() -> bool:
    try:
        _git(["--version"], ROOT)
        return True
    except GitUnavailable:
        return False


def tracked_in_git(path: Path) -> tuple[bool, str]:
    """(tracked, cause). ``cause`` names why the file cannot be read from git history."""
    path = Path(path)
    if not path.parent.is_dir():
        return False, f"{path.name}: its folder does not exist"
    try:
        _git(["rev-parse", "--show-toplevel"], path.parent)
    except GitUnavailable as exc:
        return False, f"{path.name}: no git repository contains it ({exc})"
    try:
        out = _git(["ls-files", "--error-unmatch", "--", path.name], path.parent)
    except GitUnavailable:
        return False, f"{path.name}: the file is untracked (git does not track it)"
    if not out.strip():
        return False, f"{path.name}: the file is untracked (git does not track it)"
    return True, ""


def git_log_patch(path: Path, unified: int) -> str:
    return _git(["log", "-p", f"--unified={unified}", f"--format={_COMMIT_MARK}%H", "--follow",
                 "--", path.name], path.parent)


def _split_commits(log: str) -> list[list[str]]:
    commits: list[list[str]] = []
    for line in log.splitlines():
        if line.startswith(_COMMIT_MARK):
            commits.append([])
        elif commits:
            commits[-1].append(line)
    return commits


def prd_row_changes(log: str) -> dict[str, int]:
    """Commits (other than the one that created the file) that edit each ``FR-nn`` table row."""
    counts: dict[str, int] = {}
    for lines in _split_commits(log):
        if any(l.startswith("new file mode") for l in lines):
            continue
        touched: set[str] = set()
        for l in lines:
            if l[:1] in "+-" and l[:3] not in ("+++", "---"):
                m = _FR_ROW.match(l[1:])
                if m:
                    touched.add(m.group(1))
        for t in touched:
            counts[t] = counts.get(t, 0) + 1
    return counts


def requirements_changes(log: str) -> dict[str, tuple[int, int, int]]:
    """Per ``FR-nn``: (commits, added lines, removed lines) in the matching requirement section.

    Needs a patch with the whole file as context, so the section header of each changed line is
    known. The commit that creates the file is skipped.
    """
    out: dict[str, list[int]] = {}
    for lines in _split_commits(log):
        if any(l.startswith("new file mode") for l in lines):
            continue
        cur: int | None = None
        per: dict[int, list[int]] = {}
        for l in lines:
            body = l[1:] if l[:1] in "+- " else l
            m = _REQ_HEADER.match(body.strip()) if l[:1] in "+- " else None
            if m:
                cur = int(m.group(1))
            if cur is None or l[:3] in ("+++", "---"):
                continue
            if l.startswith("+") or l.startswith("-"):
                p = per.setdefault(cur, [0, 0])
                p[0 if l.startswith("+") else 1] += 1
        for n, (a, r) in per.items():
            key = f"FR-{n:02d}"
            e = out.setdefault(key, [0, 0, 0])
            e[0] += 1
            e[1] += a
            e[2] += r
    return {k: (v[0], v[1], v[2]) for k, v in out.items()}


def describe_change(prd_commits: int, req: tuple[int, int, int] | None) -> str:
    parts = []
    if prd_commits:
        parts.append(f"PRD draft row edited in {prd_commits} commit(s)")
    if req:
        parts.append(f"requirements.md section edited in {req[0]} commit(s): +{req[1]} / -{req[2]} lines")
    return "; ".join(parts) if parts else "no textual change found in the git history of either file"


def collect_history(prd_path: Path, requirements_path: Path,
                    identifiers: list[str]) -> tuple[dict[str, str] | None, str]:
    """(descriptions by identifier, note). Descriptions are None when git history is not usable."""
    if not git_is_available():
        return None, "git is not installed or cannot be run, so no history was read"
    causes = []
    for p in (prd_path, requirements_path):
        ok, cause = tracked_in_git(p)
        if not ok:
            causes.append(cause)
    if causes:
        return None, "git history could not be used: " + "; ".join(causes)
    try:
        prd_log = git_log_patch(prd_path, 0)
        req_log = git_log_patch(requirements_path, 100000)
    except GitUnavailable as exc:
        return None, f"git log -p failed: {exc}"
    prd_counts = prd_row_changes(prd_log)
    req_counts = requirements_changes(req_log)
    return {i: describe_change(prd_counts.get(i, 0), req_counts.get(i)) for i in identifiers}, ""


# ---------------------------------------------------------------- rendering

def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _section_summary() -> list[str]:
    lines = ["## 1. Revision summary", ""]
    lines += _table(["Field", "Value"], [
        ["New version number", todo("new version number")],
        ["Date of revision", todo("date of revision")],
        ["Who carried out the revision", todo("who carried out the revision")],
        ["Who reviewed and agreed it", todo("who reviewed and agreed it")],
        ["Number of requirements changed", todo("number of requirements changed")],
        ["Number of requirements added", todo("number of requirements added")],
        ["Number of requirements removed", todo("number of requirements removed")],
    ])
    return lines + [""]


def _section_changes(identifiers: list[str], history: Mapping[str, str] | None, note: str) -> list[str]:
    lines = ["## 2. The changes", "",
             "One row per requirement identifier of the PRD draft. The textual-change column comes "
             "from git history only. Every other column is yours to fill.", ""]
    if history is None:
        lines += [f"> **Note:** {note or 'git history is unavailable'}. "
                  "The textual-change column is empty for every row.", ""]
    rows = []
    for i in identifiers:
        change = history.get(i, "") if history is not None else ""
        if change and contains_schedule_content(change):
            change = ""
        rows.append([i, change, todo("what was wrong"), todo("failed assumption"),
                     todo("trigger"), todo("decision")])
    lines += _table(CHANGE_HEADER, rows)
    return lines + [""]


def _section_assumptions() -> list[str]:
    lines = ["## 3. Assumptions that turned out to be wrong", "",
             "List each assumption of the version-one PRD and say whether it held.", ""]
    row = [todo("assumption from version one"), todo("did it hold"), todo("what you found instead"),
           todo("what you changed because of it")]
    lines += _table(["Assumption from version one", "Did it hold?", "What you found instead",
                     "What you changed because of it"], [list(row) for _ in range(3)])
    return lines + [""]


def _section_not_changed() -> list[str]:
    lines = ["## 4. What you decided not to change", ""]
    row = [todo("what looked wrong"), todo("why you left it"), todo("what it would have cost to change"),
           todo("revisit when")]
    lines += _table(["What looked wrong", "Why you left it", "What it would have cost to change",
                     "Revisit when?"], [list(row) for _ in range(2)])
    return lines + [""]


def _section_reflection() -> list[str]:
    lines = ["## 5. The reflection", ""]
    lines += _table(["Question", "Your answer"], [[q, ""] for q in REFLECTION_QUESTIONS])
    return lines + [""]


def generate_stage5_revision_log(prd_draft_text: str, requirements_text: str, git_available: bool, *,
                                 history: Mapping[str, str] | None = None, note: str = "") -> str:
    """Return the five Stage 5 sections as Markdown (no banner; ``write_draft`` adds it).

    ``history`` maps an identifier to its one-line textual change, read from git by the caller.
    It is ignored (rows stay empty) when ``git_available`` is false. ``note`` names the cause.
    """
    identifiers = requirement_identifiers(prd_draft_text, requirements_text)
    use = history if git_available and history is not None else None
    if not git_available and not note:
        note = "git history is unavailable"
    lines = ["# Stage 5: PRD Revision Log", ""]
    lines += _section_summary()
    lines += _section_changes(identifiers, use, note)
    lines += _section_assumptions()
    lines += _section_not_changed()
    lines += _section_reflection()
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def find_requirements_file(explicit: str | Path | None = None, root: Path = ROOT) -> Path:
    candidates = [Path(explicit)] if explicit else [
        root / ".kiro" / "specs" / SPEC_NAME / "requirements.md",
        root.parent / ".kiro" / "specs" / SPEC_NAME / "requirements.md",
    ]
    for c in candidates:
        if c.is_file():
            return c
    return candidates[0]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.stage5_revision_log")
    ap.add_argument("--prd-file", default=str(ROOT / PRD_RELATIVE))
    ap.add_argument("--requirements-file", default=None)
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    prd_path = Path(args.prd_file)
    req_path = find_requirements_file(args.requirements_file)
    missing = [str(p) for p in (prd_path, req_path) if not p.is_file()]
    if missing:
        print("error: file not found: " + ", ".join(missing), file=sys.stderr)
        return 1
    prd_text = prd_path.read_text(encoding="utf-8")
    req_text = req_path.read_text(encoding="utf-8")
    identifiers = requirement_identifiers(prd_text, req_text)
    history, note = collect_history(prd_path, req_path, identifiers)
    body = generate_stage5_revision_log(prd_text, req_text, history is not None,
                                        history=history, note=note)
    out = Path(args.output) / OUTPUT_NAME
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ok = write_draft(out, body)
    for x in w:
        print(f"warning: {x.message}", file=sys.stderr)
    if note:
        print(f"note: {note}", file=sys.stderr)
    if ok:
        print(f"wrote {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
