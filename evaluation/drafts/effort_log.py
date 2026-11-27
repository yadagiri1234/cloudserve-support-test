"""Effort log stub generator (Requirements 26.2, 34).

    python -m evaluation.drafts.effort_log [--output DIR]

Writes ``docs/submission/effort_log.md`` once. The file follows the eight sections of the pack's
effort log. Every user-entered cell is ``TODO(user)``. Nothing is read from timestamps, git
history or metrics, and no hour value, signature, name or date is written. An existing file is
never touched, edited or not, so this draft bypasses the marker-region update. A new file still
starts with the Draft_Banner.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from evaluation.drafts.common import SUBMISSION_DIR, render_with_banner

OUTPUT_NAME = "effort_log.md"
USER = "TODO(user)"

STAGES = (
    "1. Discovery",
    "2. Requirements",
    "3. Prompt library",
    "4. Sprint plan",
    "5. Build and revision",
    "6. Report, video, packaging",
    "Total",
)
DAILY_HEADER = ["Date", "Task", "Stage", "Hours", "What it produced", "Blocked by anything?"]
DAILY_ROWS = 3
ESTIMATE_ROWS = 5
QUESTIONS = (
    "Which task took far longer than you expected, and why?",
    "Which task was easier than you expected, and why?",
    "What would you allocate differently if you started again on Monday?",
    "What did you spend time on that turned out not to matter?",
)


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return lines + [""]


def _daily(number: int, title: str) -> list[str]:
    lines = [f"## {number}. {title}", ""]
    return lines + _table(DAILY_HEADER, [[USER] * len(DAILY_HEADER) for _ in range(DAILY_ROWS)])


def generate_effort_log_stub() -> str:
    """Return the eight-section stub as Markdown (no banner; the writer adds it)."""
    lines = ["# Effort Log", "",
             "Fill this in yourself as you work. Nothing here is calculated or inferred.", ""]

    lines += ["## 1. Your details", ""]
    lines += _table(["Field", "Value"], [
        ["Full name", USER],
        ["Project start date", USER],
        ["Target submission date", USER],
        ["Hours available per week", USER],
    ])

    lines += ["## 2. Summary of hours by stage", ""]
    lines += _table(["Stage", "Planned hours", "Actual hours", "Difference", "Why the difference"],
                    [[s, USER, USER, USER, USER] for s in STAGES])

    lines += _daily(3, "Week one: daily entries")
    lines += _daily(4, "Week two: daily entries")
    lines += _daily(5, "Week three: daily entries")

    lines += ["## 6. Estimates against reality", ""]
    lines += _table(["Item", "Estimated hours", "Actual hours", "Why the difference"],
                    [[USER] * 4 for _ in range(ESTIMATE_ROWS)])

    lines += ["## 7. Where the time went unexpectedly", ""]
    lines += _table(["Question", "Your answer"], [[q, USER] for q in QUESTIONS])

    lines += ["## 8. Declaration", ""]
    lines += _table(["Full name", "Signature", "Date", "Total hours recorded"], [[USER] * 4])

    return "\n".join(lines)


def should_regenerate(existing_path: Path) -> bool:
    """False whenever the file exists, edited or not."""
    return not Path(existing_path).exists()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.effort_log")
    ap.add_argument("--output", default=str(SUBMISSION_DIR))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    out = Path(args.output) / OUTPUT_NAME
    if not should_regenerate(out):
        print(f"{out} already exists; left unchanged")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as fh:
        fh.write(render_with_banner(generate_effort_log_stub() + "\n"))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
