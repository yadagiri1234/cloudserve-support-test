"""Stage 3 (Prompt library) draft generator (Requirements 26, 30).

    python -m evaluation.drafts.stage3_prompts [--spec-dir DIR] [--register prompts/REGISTER.md]
                                               [--output docs/submission]

Writes ``stage_3_prompt_library.md`` through ``write_draft``. Specifications are taken from the
requirements text; judgement fields stay ``TODO(user)``. No schedule content is written.
"""
from __future__ import annotations

import argparse
import re
import sys
import warnings
from pathlib import Path
from typing import Any, Iterable

from evaluation.drafts.common import (
    contains_schedule_content,
    todo,
    write_draft,
)

ROOT = Path(__file__).resolve().parents[2]
SPEC_NAME = "cloudserve-support-triage-system"
REGISTER_PATH = ROOT / "prompts" / "REGISTER.md"
OUTPUT_NAME = "stage_3_prompt_library.md"

CATEGORIES = (
    ("Specification prompts", "Convert a requirement into a technical specification and a set of acceptance criteria."),
    ("Build prompts", "The instructions that run inside the system itself: classification, retrieval framing, answer drafting."),
    ("Review prompts", "Critique your own specifications and code against the requirements they came from."),
    ("Evaluation prompts", "Judge answer quality, detect unsupported claims, compare against expert answers."),
)
CHECKLIST = (
    "States the role and the task separately",
    "Inputs are clearly delimited",
    "Output format is specified exactly",
    "Says what to do when the answer is not known",
    "Examples are representative",
    "Forbids what must never happen",
)
_PROMPT_ID = re.compile(r"PR-\d+")
_REQ_HEADING = re.compile(r"^###\s+Requirement\s+(\d+):\s*(.*?)\s*$")
_CRITERION = re.compile(r"^(\d+)\.\s+(.*\S)\s*$")
_TRIGGER = re.compile(r"^(?:WHEN|WHERE|IF|WHILE)\b(.*?),\s+(?:THEN\s+)?(THE\b.*)$", re.DOTALL)
_SHALL = re.compile(r"\bSHALL(?:\s+NOT)?\b\s*(.*)$", re.DOTALL)


# ---------------------------------------------------------------- inputs

def find_spec_dir(explicit: str | Path | None = None, root: Path = ROOT) -> Path | None:
    candidates = [Path(explicit)] if explicit else [
        root / ".kiro" / "specs" / SPEC_NAME,
        root.parent / ".kiro" / "specs" / SPEC_NAME,
    ]
    for c in candidates:
        if (c / "requirements.md").is_file():
            return c
    return None


def parse_requirements(text: str) -> list[dict[str, str]]:
    """One entry per acceptance criterion: id ``N.M``, title, text."""
    specs: list[dict[str, str]] = []
    number, title = None, ""
    for line in text.splitlines():
        h = _REQ_HEADING.match(line)
        if h:
            number, title = h.group(1), h.group(2)
            continue
        if line.startswith("### ") or line.startswith("## "):
            number = None
            continue
        if number is None:
            continue
        c = _CRITERION.match(line)
        if c:
            specs.append({"id": f"{number}.{c.group(1)}", "title": title, "text": c.group(2)})
    return specs


def load_requirement_specs(spec_dir: Path | None) -> list[dict[str, str]]:
    if spec_dir is None:
        return []
    return parse_requirements((spec_dir / "requirements.md").read_text(encoding="utf-8"))


def parse_register(text: str) -> list[dict[str, Any]]:
    """Rows of the register table: file, version, prompt_id, purpose, requirement_ids."""
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0].startswith("prompts/"):
            continue
        m = _PROMPT_ID.search(cells[1])
        rows.append({
            "file": cells[0],
            "version": cells[1],
            "prompt_id": m.group(0) if m else cells[1],
            "purpose": cells[2],
            "requirement_ids": [r.strip() for r in cells[3].split(",") if r.strip()],
        })
    return rows


# ---------------------------------------------------------------- rendering

def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: Iterable[str], rows: list[list[Any]]) -> list[str]:
    header = list(header)
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _safe(text: str, field: str) -> str:
    """Requirement wording is copied only when it carries no schedule content."""
    if contains_schedule_content(text):
        return todo(f"{field} (source wording omitted; see requirements)")
    return text


def _split_spec(text: str) -> tuple[str, str, str]:
    """(input, output structure, acceptance statement) from a criterion's text."""
    trigger = _TRIGGER.match(text)
    if trigger:
        rest = trigger.group(2)
        inp = text[: len(text) - len(rest)].rstrip(", ").strip()
    else:
        inp, rest = None, text
    shall = _SHALL.search(rest)
    out = shall.group(1).strip().rstrip(".") if shall else None
    return (
        _safe(inp, "input") if inp else todo("input"),
        _safe(out, "output structure") if out else todo("output structure"),
        _safe(text, "acceptance statement"),
    )


def _section_specs(specs: list[dict[str, str]], spec_note: str | None) -> list[str]:
    lines = ["## 1. From requirement to specification", ""]
    if not specs:
        lines += [spec_note or todo("requirements text not available; list requirement specifications"), ""]
        return lines
    rows = []
    for s in specs:
        inp, out, acc = _split_spec(s["text"])
        rows.append([s["id"], inp, out, acc])
    lines += _table(["Requirement ID", "Input", "Output structure", "Acceptance statement"], rows)
    lines.append("")
    return lines


def _section_register(register_text: str) -> list[str]:
    return ["## 2. The prompt register", "", register_text.strip("\n"), ""]


def _section_checklist(register: list[dict[str, Any]]) -> list[str]:
    lines = ["## 3. What makes a prompt worth keeping", ""]
    lines += _table(["Category", "What these prompts do"], [list(c) for c in CATEGORIES])
    lines += ["", "### Prompt checklist", ""]
    if not register:
        lines += [todo("no prompts registered"), ""]
        return lines
    rows = [[r["prompt_id"], *([todo("check")] * len(CHECKLIST))] for r in register]
    lines += _table(["Prompt", *CHECKLIST], rows)
    lines += ["", "Injection defence per build prompt: " + todo("record how each build prompt defends"), ""]
    return lines


def traceability_gaps(register: list[dict[str, Any]], specs: list[dict[str, str]]):
    """(requirement ids with no prompt, prompt ids with no requirement id)."""
    covered = {rid for r in register for rid in r["requirement_ids"]}
    no_prompt = [s["id"] for s in specs if s["id"] not in covered]
    no_req = [r["prompt_id"] for r in register if not r["requirement_ids"]]
    return no_prompt, no_req


def _section_traceability(register: list[dict[str, Any]], specs: list[dict[str, str]]) -> list[str]:
    lines = ["## 4. Traceability check", ""]
    no_prompt, no_req = traceability_gaps(register, specs)
    by_req: dict[str, list[str]] = {}
    for r in register:
        for rid in r["requirement_ids"]:
            by_req.setdefault(rid, []).append(r["prompt_id"])
    rows = []
    for s in specs:
        prompts = by_req.get(s["id"], [])
        gap = "No prompt covers this requirement" if not prompts else ""
        rows.append([s["id"], todo("specification written?"), ", ".join(prompts), todo("test case identifier"), gap])
    for pid in no_req:
        rows.append([todo("requirement identifier"), todo("specification written?"), pid,
                     todo("test case identifier"), "Prompt has no requirement identifier"])
    lines += _table(["Requirement ID", "Specification written?", "Prompts covering it",
                     "Test case identifier", "Gaps"], rows)
    lines += ["", f"Requirement identifiers with no prompt: {len(no_prompt)}",
              f"Prompt identifiers with no requirement identifier: {len(no_req)}", ""]
    return lines


def generate_stage3_prompts(
    prompt_register: str | Iterable[dict[str, Any]],
    requirement_specs: list[dict[str, str]],
    register_text: str | None = None,
    spec_note: str | None = None,
) -> str:
    """Return the four Stage 3 sections as Markdown (no banner; ``write_draft`` adds it).

    ``prompt_register`` is the text of prompts/REGISTER.md (rendered unmodified) or the parsed rows.
    """
    if isinstance(prompt_register, str):
        register_text = prompt_register
        register = parse_register(prompt_register)
    else:
        register = list(prompt_register)
        if register_text is None:
            register_text = "\n".join(
                ["| file | version | purpose | requirement ids |", "| --- | --- | --- | --- |"]
                + [f"| {r['file']} | {r['version']} | {r['purpose']} | {', '.join(r['requirement_ids'])} |"
                   for r in register])
    lines = ["# Stage 3: Prompt Library", ""]
    lines += _section_specs(requirement_specs, spec_note)
    lines += _section_register(register_text)
    lines += _section_checklist(register)
    lines += _section_traceability(register, requirement_specs)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.stage3_prompts")
    ap.add_argument("--spec-dir", default=None)
    ap.add_argument("--register", default=str(REGISTER_PATH))
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    reg = Path(args.register)
    if not reg.is_file():
        print(f"error: prompt register not found: {reg}", file=sys.stderr)
        return 1
    spec_dir = find_spec_dir(args.spec_dir)
    note = None
    if spec_dir is None:
        note = todo("requirements.md not found; rerun with --spec-dir to list requirement specifications")
        print("warning: requirements.md not found; specification section left as TODO(user)", file=sys.stderr)
    body = generate_stage3_prompts(reg.read_text(encoding="utf-8"), load_requirement_specs(spec_dir),
                                   spec_note=note)
    out = Path(args.output) / OUTPUT_NAME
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
