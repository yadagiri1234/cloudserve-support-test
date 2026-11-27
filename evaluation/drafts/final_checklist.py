"""Final checklist draft generator (Requirements 26, 38).

    python -m evaluation.drafts.final_checklist [--output DIR]

Writes ``final_checklist.md`` through ``write_draft``. Every item is unchecked; the generator
never marks an item complete. Items with an automated command name it beside the item.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from evaluation.drafts.common import count_todo_markers, write_draft

ROOT = Path(__file__).resolve().parents[2]
SUBMISSION_DIR = ROOT / "docs" / "submission"
OUTPUT_NAME = "final_checklist.md"

# (item text, automated command or None). Order follows the Submission Guide checklist.
GUIDE_ITEMS: tuple[tuple[str, str | None], ...] = (
    ("The archive is named FirstnameLastname_Capstone_Submission.zip with no spaces.",
     "python -m evaluation.check_submission --archive <zip>"),
    ("The archive contains exactly four top-level folders with the prescribed names.",
     "python -m evaluation.check_submission --archive <zip>"),
    ("The video runs, the audio is audible and the screen content is legible.", None),
    ("The video runs between eighteen and twenty-two minutes.", None),
    ("The live demonstration includes a success, an escalation and a guardrail firing.", None),
    ("The report is a single PDF and follows the prescribed section order.",
     "python -m evaluation.check_submission --archive <zip>"),
    ("Every figure and table in the report is numbered and referred to in the text.", None),
    ("The effort log has entries throughout the three weeks, not only at the end.", None),
    ("The repository runs from a clean checkout following your own README.",
     "python scripts/rehearse_clean_checkout.py"),
    ("No credentials appear anywhere in the repository or its history.",
     "python scripts/repo_scan.py"),
    ("All five stage workbooks are included and completed.", None),
    ("The requirements revision log shows at least one substantive change.", None),
    ("The hidden evaluation set was used once, and the report says when (Hidden_Set_Statement).", None),
    ("The report contains your declaration of AI tool use.", None),
    ("The archive is submitted in time.", None),
)

# Gate, scan, checker and test items required by Requirement 38.2 beyond the guide wording.
GATE_ITEMS: tuple[tuple[str, str | None], ...] = (
    ("Gate: the clean-checkout rehearsal passed and docs/rehearsal_log.md records the result.",
     "python scripts/rehearse_clean_checkout.py"),
    ("Secret_Scan: no finding in tracked files or git history.", "python scripts/repo_scan.py"),
    ("Archive_Checker: the final archive passes every check.",
     "python -m evaluation.check_submission --archive <zip>"),
    ("The test suite passes.", "python -m pytest tests/ -v"),
    ("AI-tool-use declaration: written in the report in your own words.", None),
    ("Hidden_Set_Statement: the report states when the hidden set was used, once.", None),
    ("Five stage workbooks: each is completed by you.", None),
    ("Effort log: entries are dated throughout the project, written by you.", None),
)


def count_todo_markers_in_tree(folder: str | Path) -> dict[str, int]:
    """Return ``{relative path: TODO(user) count}`` for every Markdown file under ``folder``."""
    base = Path(folder)
    counts: dict[str, int] = {}
    if not base.is_dir():
        return counts
    for p in sorted(base.rglob("*.md")):
        if p.is_file():
            text = p.read_text(encoding="utf-8", errors="replace")
            counts[p.relative_to(base).as_posix()] = count_todo_markers(text)
    return counts


def _item(entry: tuple[str, str | None] | str) -> str:
    text, cmd = (entry, None) if isinstance(entry, str) else entry
    return f"- [ ] {text}" + (f" Command: `{cmd}`" if cmd else "")


def generate_final_checklist(
    gate_items: Iterable[tuple[str, str | None] | str] | None = None,
    todo_marker_counts: Mapping[str, int] | None = None,
) -> str:
    """Return the checklist as Markdown (no banner; ``write_draft`` adds it).

    ``gate_items`` defaults to ``GATE_ITEMS``. All items are rendered unchecked.
    """
    gates: Sequence = tuple(GATE_ITEMS if gate_items is None else gate_items)
    lines = [
        "# Final checklist", "",
        "Tick each item yourself after you have checked it. Nothing here is ticked for you.", "",
        "## Submission guide items", "",
    ]
    lines += [_item(e) for e in GUIDE_ITEMS]
    lines += ["", "## Gate and automated checks", ""]
    lines += [_item(e) for e in gates]
    lines += ["", "## Documents with unresolved user markers", ""]
    counts = dict(todo_marker_counts or {})
    if not counts:
        lines.append("No documents were found under docs/submission/.")
    else:
        lines += ["| File | Unresolved markers |", "| --- | --- |"]
        lines += [f"| {name} | {n} |" for name, n in sorted(counts.items())]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.final_checklist")
    ap.add_argument("--output", default=str(SUBMISSION_DIR))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    out_dir = Path(args.output)
    counts = {k: v for k, v in count_todo_markers_in_tree(out_dir).items() if k != OUTPUT_NAME}
    body = generate_final_checklist(None, counts)
    out = out_dir / OUTPUT_NAME
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ok = write_draft(out, body)
    for x in w:
        print(f"warning: {x.message}", file=sys.stderr)
    if ok:
        print(f"wrote {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
