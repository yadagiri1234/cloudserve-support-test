"""Stage 4 (Sprint plan) draft generator (Requirements 26, 31).

    python -m evaluation.drafts.stage4_sprint [--tasks-file PATH] [--spec-dir DIR] [--output docs/submission]

Parses the spec's ``tasks.md`` into backlog rows, orders them by dependency and writes
``stage_4_sprint_plan.md`` through ``write_draft``. No task is assigned to any calendar position.
Estimates carry the Suggestion_Label; owner, priority, capacity and check-in fields stay
``TODO(user)``. The current completion marker of each task is copied from ``tasks.md``.
"""
from __future__ import annotations

import argparse
import heapq
import json
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from evaluation.drafts.common import (
    SUGGESTION_LABEL,
    contains_schedule_content,
    suggestion,
    todo,
    write_draft,
)
from evaluation.drafts.stage3_prompts import find_spec_dir, load_requirement_specs

ROOT = Path(__file__).resolve().parents[2]
SPEC_NAME = "cloudserve-support-triage-system"
OUTPUT_NAME = "stage_4_sprint_plan.md"

_TASK_LINE = re.compile(r"^(\s*)- \[(.)\](\*?)\s+(\d+(?:\.\d+)*)\.?\s+(.*\S)\s*$")
_REQ_LINE = re.compile(r"_Requirements?:\s*([^_]*)_")
_VALIDATES = re.compile(r"\*\*Validates:\s*Requirements?\s+([^*]*)\*\*")
_REQ_TOKEN = re.compile(r"\d+(?:\.\d+)?")
_GRAPH_BLOCK = re.compile(r"## Task Dependency Graph.*?```json\s*(\{.*?\})\s*```", re.DOTALL)

# Design: acceptance criterion -> requirement numbers (Requirement 20.4).
A_CRITERIA: dict[str, tuple[str, ...]] = {
    "A1": ("1", "24"), "A2": ("2",), "A3": ("3",), "A4": ("4",), "A5": ("5",), "A6": ("6",),
    "A7": ("7", "25"), "A8": ("8",), "A9": ("1", "11", "15"), "A10": ("15", "16"),
    "A11": ("9", "10", "11", "12"), "A12": ("18",),
}
PROTECTED_CRITERIA = ("A1", "A9")
_PROTECTED_REQS = {r for a in PROTECTED_CRITERIA for r in A_CRITERIA[a]}


@dataclass
class TaskRow:
    task_id: str
    title: str
    marker: str                      # " ", "x", "-", "~"
    optional: bool
    requirement_ids: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    group: str = ""                  # title of the top-level task holding this one


class TasksFileError(Exception):
    pass


# ---------------------------------------------------------------- parsing

def _id_key(task_id: str) -> tuple[int, ...]:
    return tuple(int(p) for p in task_id.split("."))


def _req_ids(text: str) -> list[str]:
    seen: list[str] = []
    for t in _REQ_TOKEN.findall(text):
        if t not in seen:
            seen.append(t)
    return seen


def parse_graph(text: str) -> list[list[str]]:
    """Waves of task identifiers from the Task Dependency Graph (empty if absent)."""
    m = _GRAPH_BLOCK.search(text)
    if not m:
        return []
    data = json.loads(m.group(1))
    return [list(w.get("tasks", [])) for w in sorted(data.get("waves", []), key=lambda w: w.get("id", 0))]


def parse_tasks(text: str) -> list[TaskRow]:
    """One TaskRow per leaf task (a task with no sub-tasks), in document order.

    Dependencies come from the graph waves: a task depends on every task of the wave
    immediately before its own wave. Tasks absent from the graph have no dependencies.
    """
    entries: list[dict] = []
    current: dict | None = None
    group = ""
    for line in text.splitlines():
        m = _TASK_LINE.match(line)
        if m:
            tid = m.group(4)
            if "." not in tid:
                group = m.group(5)
            current = {"id": tid, "title": m.group(5), "marker": m.group(2),
                       "optional": m.group(3) == "*", "reqs": [], "val": [], "group": group}
            entries.append(current)
            continue
        if current is None:
            continue
        if line.startswith("## "):
            current = None
            continue
        for r in _REQ_LINE.findall(line):
            current["reqs"] += [x for x in _req_ids(r) if x not in current["reqs"]]
        for r in _VALIDATES.findall(line):
            current["val"] += [x for x in _req_ids(r) if x not in current["val"]]

    ids = [e["id"] for e in entries]
    leaves = [e for e in entries if not any(o.startswith(e["id"] + ".") for o in ids)]

    waves = parse_graph(text)
    wave_of: dict[str, int] = {}
    for i, w in enumerate(waves):
        for t in w:
            wave_of.setdefault(t, i)
    known = {e["id"] for e in leaves}

    rows = []
    for e in leaves:
        w = wave_of.get(e["id"])
        deps = sorted((t for t in waves[w - 1] if t in known and t != e["id"]), key=_id_key) if w else []
        rows.append(TaskRow(
            task_id=e["id"], title=e["title"], marker=e["marker"], optional=e["optional"],
            requirement_ids=e["reqs"] or e["val"], dependencies=deps, group=e["group"],
        ))
    return rows


def load_tasks(path: str | Path) -> list[TaskRow]:
    p = Path(path)
    if not p.is_file():
        raise TasksFileError(f"tasks.md not found: {p}")
    return parse_tasks(p.read_text(encoding="utf-8"))


def find_tasks_file(explicit: str | Path | None = None, root: Path = ROOT) -> Path:
    """Path of tasks.md; when none exists the first candidate is returned (caller reports it)."""
    candidates = [Path(explicit)] if explicit else [
        root / ".kiro" / "specs" / SPEC_NAME / "tasks.md",
        root.parent / ".kiro" / "specs" / SPEC_NAME / "tasks.md",
    ]
    for c in candidates:
        if c.is_file():
            return c
    return candidates[0]


# ---------------------------------------------------------------- ordering

def topological_order(tasks: list[TaskRow]) -> list[TaskRow]:
    """Kahn's algorithm; ready tasks are taken in task-identifier order."""
    by_id = {t.task_id: t for t in tasks}
    indeg = {t.task_id: 0 for t in tasks}
    children: dict[str, list[str]] = {t.task_id: [] for t in tasks}
    for t in tasks:
        for d in t.dependencies:
            if d in by_id:
                indeg[t.task_id] += 1
                children[d].append(t.task_id)
    heap = [(_id_key(i), i) for i, n in indeg.items() if n == 0]
    heapq.heapify(heap)
    out: list[TaskRow] = []
    while heap:
        _, i = heapq.heappop(heap)
        out.append(by_id[i])
        for c in children[i]:
            indeg[c] -= 1
            if indeg[c] == 0:
                heapq.heappush(heap, (_id_key(c), c))
    if len(out) != len(tasks):
        raise ValueError("dependency cycle among tasks: " +
                         ", ".join(sorted(i for i, n in indeg.items() if n > 0)))
    return out


# ---------------------------------------------------------------- estimates and definition of done

def estimate_hours(task: TaskRow) -> str:
    """Rough heuristic by kind of task; always a suggestion."""
    title = task.title.lower()
    if "checkpoint" in title:
        h = 0.5
    elif "property test" in title:
        h = 1.5
    elif "test" in title:
        h = 2
    elif "implement" in title or "build" in title:
        h = 4
    else:
        h = 3
    return suggestion(f"{h:g} h (heuristic by task kind)")


def _safe(text: str, fallback: str) -> str:
    return fallback if contains_schedule_content(text) else text


def _short(text: str, limit: int = 110) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def definition_of_done(task: TaskRow, specs: list[dict[str, str]]) -> str:
    """Acceptance criteria of the linked requirements, quoted by identifier."""
    if not task.requirement_ids:
        return todo("definition of done (task links no requirement)")
    by_id = {s["id"]: s for s in specs}
    parts: list[str] = []
    for rid in task.requirement_ids:
        if "." in rid:
            crit = [by_id[rid]] if rid in by_id else []
        else:
            crit = [s for s in specs if s["id"].split(".")[0] == rid][:1]
        for s in crit:
            parts.append(f"{s['id']}: " + _safe(_short(s["text"]), "see requirements.md"))
    if not parts:
        return todo("definition of done (linked criteria not found)")
    shown = parts[:3]
    extra = f"; plus {len(parts) - 3} more linked criteria" if len(parts) > 3 else ""
    return "Meets " + " / ".join(shown) + extra


# ---------------------------------------------------------------- drop-list

def _top(rid: str) -> str:
    return rid.split(".")[0]


def _criteria_for(req_numbers: Iterable[str]) -> list[str]:
    nums = set(req_numbers)
    return [a for a, rs in A_CRITERIA.items() if nums & set(rs)]


_DROP_TIERS = (
    ("Optional tests (items marked optional)",
     lambda t: t.optional,
     "Verification coverage shrinks. No acceptance criterion loses its implementation."),
    ("Documentation-track drafts",
     lambda t: "documentation track" in t.group.lower(),
     "Drafts for the submission documents must be written by hand."),
    ("Monitoring and dashboards",
     lambda t: re.search(r"grafana|monitor|dashboard|metrics endpoint", t.title.lower()) is not None,
     "Operational visibility is reduced. Evaluation results are unaffected."),
    ("Continuous integration pipeline",
     lambda t: re.search(r"\bci\b|github actions|workflow", t.title.lower()) is not None,
     "Tests run by hand instead of on every push."),
)


def build_drop_list(tasks: list[TaskRow]) -> list[dict]:
    """Drop-list tiers in increasing impact on A1 to A12.

    A task linked to a requirement behind A1 or A9 is never listed, so those stay ahead of any cut.
    """
    taken: set[str] = set()
    tiers = []
    for name, pred, consequence in _DROP_TIERS:
        members = []
        for t in tasks:
            if t.task_id in taken or not pred(t):
                continue
            if _PROTECTED_REQS & {_top(r) for r in t.requirement_ids}:
                continue
            members.append(t)
            taken.add(t.task_id)
        if not members:
            continue
        reqs = sorted({_top(r) for t in members for r in t.requirement_ids}, key=int)
        tiers.append({
            "name": name,
            "tasks": [t.task_id for t in members],
            "requirements": reqs,
            "criteria": _criteria_for(reqs),
            "consequence": consequence,
        })
    return tiers


# ---------------------------------------------------------------- rendering

_MARKERS = {" ": "[ ] not started", "x": "[x] complete", "-": "[-] in progress", "~": "[~] queued"}


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _title(t: TaskRow) -> str:
    return _safe(t.title, f"task {t.task_id}") + (" (optional)" if t.optional else "")


def _marker(t: TaskRow) -> str:
    return _MARKERS.get(t.marker, f"[{t.marker}]")


def _section_capacity() -> list[str]:
    lines = ["## 1. Capacity", "",
             "Record the time you can really commit before reading the plan below.", ""]
    lines += _table(["Item", "Your entry"], [
        ["Hours realistically available", todo("hours available")],
        ["Other commitments", todo("other commitments")],
        ["Times you cannot work", todo("times you cannot work")],
    ])
    return lines + [""]


def _section_backlog(tasks: list[TaskRow], specs: list[dict[str, str]]) -> list[str]:
    lines = ["## 2. Backlog", "",
             "One row per leaf task in tasks.md, in task-list order. Status is the completion marker "
             "in tasks.md when this draft was generated. Estimates are suggestions.", ""]
    rows = [[t.task_id, _title(t), _marker(t), ", ".join(t.requirement_ids) or todo("requirements"),
             ", ".join(t.dependencies) or "none", estimate_hours(t), todo("owner"), todo("priority"),
             definition_of_done(t, specs)] for t in tasks]
    lines += _table(["ID", "Item", "Status", "Requirements", "Depends on", "Est. hours", "Owner",
                     "Priority", "Definition of done"], rows)
    return lines + [""]


def _section_plan(tasks: list[TaskRow]) -> list[str]:
    ordered = topological_order(tasks)
    lines = ["## 3. Dependency-ordered plan", "",
             "Order of work by dependency only (ties broken by task identifier). The position is a "
             "sequence number, not a calendar slot.", ""]
    rows = [[i, t.task_id, _title(t), ", ".join(t.dependencies) or "none", _marker(t)]
            for i, t in enumerate(ordered, 1)]
    lines += _table(["Order", "ID", "Item", "Depends on", "Status"], rows)
    return lines + [""]


def _section_drop_list(tasks: list[TaskRow]) -> list[str]:
    lines = ["## 4. Drop-list", "",
             "Cut in this order when time runs short, lowest impact on acceptance criteria A1 to A12 "
             "first. Items needed for A1 and A9 are never listed. "
             f"Every entry is a suggestion ({SUGGESTION_LABEL}).", ""]
    rows = []
    for n, tier in enumerate(build_drop_list(tasks), 1):
        crit = ", ".join(tier["criteria"]) or "none directly"
        reqs = ", ".join(f"Requirement {r}" for r in tier["requirements"]) or "none"
        rows.append([
            suggestion(f"{n}. {tier['name']}"),
            ", ".join(tier["tasks"]),
            reqs,
            crit,
            suggestion(tier["consequence"]),
            todo("what you will say about it in the report"),
        ])
    lines += _table(["Cut order and item", "Tasks", "Requirements affected", "Criteria touched",
                     "Consequence of cutting it", "What to say in the report"], rows)
    return lines + [""]


def _section_checkin() -> list[str]:
    lines = ["## 5. Check-in record", "",
             "Answer the same three questions at the start of each working session.", ""]
    lines += _table(["Date", "Finished since last check-in", "Doing now", "Blocked by"],
                    [[todo("date"), todo("finished"), todo("doing now"), todo("blocked by")]])
    return lines + [""]


def generate_stage4_sprint(tasks: list[TaskRow], requirement_specs: list[dict[str, str]] | None = None) -> str:
    """Return the five Stage 4 sections as Markdown (no banner; ``write_draft`` adds it)."""
    specs = requirement_specs or []
    lines = ["# Stage 4: Sprint Plan", ""]
    lines += _section_capacity()
    lines += _section_backlog(tasks, specs)
    lines += _section_plan(tasks)
    lines += _section_drop_list(tasks)
    lines += _section_checkin()
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.stage4_sprint")
    ap.add_argument("--tasks-file", default=None)
    ap.add_argument("--spec-dir", default=None)
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    tasks_path = find_tasks_file(args.tasks_file)
    if not tasks_path.is_file():
        print(f"error: tasks.md not found: {tasks_path}", file=sys.stderr)
        return 1
    spec_dir = find_spec_dir(args.spec_dir) or find_spec_dir(tasks_path.parent)
    specs = load_requirement_specs(spec_dir)
    if not specs:
        print("warning: requirements.md not found; definitions of done left as TODO(user)", file=sys.stderr)
    body = generate_stage4_sprint(load_tasks(tasks_path), specs)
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
