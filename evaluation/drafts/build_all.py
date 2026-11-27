"""Run discovery and every draft generator in order (Requirements 26.1, 26.6, 31.7, 33.9, 34.5, 35.8, 38.5).

    python -m evaluation.drafts.build_all --dev-tickets <path> --metrics <path> --history <path>

Order: discovery, stage1, stage2, stage3, stage4, stage5, governance, effort log
(write-once), report skeleton, video outline, final checklist (last, so its marker
table counts every other file). Each generator's own ``main`` is called, so the
marked-region merge (``write_draft``) and the effort log's write-once behaviour are
unchanged. A missing Metrics_Report or Run_History_File yields TODO(run harness)
placeholders. The exit status is non-zero only when a generator fails its own
documented precondition (missing tasks.md, requirements file, prompt register, or
risk control), and the failing generator and reason are named.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import sys
from pathlib import Path
from typing import Callable

from evaluation import discovery_analysis as da
from evaluation.drafts import (
    effort_log,
    final_checklist,
    governance,
    report_skeleton,
    stage1,
    stage2_prd,
    stage3_prompts,
    stage4_sprint,
    stage5_revision_log,
    video_outline,
)
from evaluation.drafts.common import count_todo_markers

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "docs" / "submission"
DEFAULT_EVIDENCE = ROOT / "docs" / "evidence"
DEFAULT_DEV_TICKETS = ROOT / "data" / "development_tickets.json"
RESULTS_DIR = ROOT / "evaluation" / "results"
DEFAULT_HISTORY = RESULTS_DIR / "run_history.jsonl"
MARKER_WARNING = "markers missing"  # write_draft leaves a user-owned file untouched


def find_latest_metrics(results_dir: Path) -> Path | None:
    """Newest metrics.json under ``results_dir`` (ties broken by path for determinism)."""
    if not results_dir.is_dir():
        return None
    found = [p for p in results_dir.rglob("metrics.json") if p.is_file()]
    if not found:
        return None
    return max(found, key=lambda p: (p.stat().st_mtime_ns, str(p)))


def _run(name: str, fn: Callable[[list[str]], int], argv: list[str]) -> tuple[int, str]:
    """Call a generator's main, echo its output, and return (status, stderr text)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = fn(argv)
        except SystemExit as exc:  # argparse errors
            rc = exc.code if isinstance(exc.code, int) else 1
        except Exception as exc:  # a generator crashed: report it, keep going
            print(f"error: {type(exc).__name__}: {exc}", file=err)
            rc = 1
    for line in out.getvalue().splitlines():
        print(f"[{name}] {line}")
    for line in err.getvalue().splitlines():
        print(f"[{name}] {line}", file=sys.stderr)
    return rc, err.getvalue()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.build_all")
    ap.add_argument("--dev-tickets", default=str(DEFAULT_DEV_TICKETS))
    ap.add_argument("--metrics", default=None, help="Metrics_Report (default: newest metrics.json under evaluation/results/)")
    ap.add_argument("--history", default=None, help="Run_History_File (default: evaluation/results/run_history.jsonl if present)")
    ap.add_argument("--output-dir", default=str(DEFAULT_OUTPUT))
    ap.add_argument("--evidence-dir", default=None,
                    help="where findings.json is kept (default: docs/evidence, or <output-dir>/../evidence for a custom --output-dir)")
    ap.add_argument("--spec-dir", default=None)
    ap.add_argument("--tasks-file", default=None)
    ap.add_argument("--requirements-file", default=None)
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    if da.is_forbidden_input(args.dev_tickets):
        print(f"error: refusing {Path(args.dev_tickets).name}: {da.REFUSAL_MESSAGE}.", file=sys.stderr)
        return 2

    out_dir = Path(args.output_dir)
    if args.evidence_dir:
        evidence = Path(args.evidence_dir)
    elif out_dir.resolve() == DEFAULT_OUTPUT.resolve():
        evidence = DEFAULT_EVIDENCE
    else:
        evidence = out_dir.parent / "evidence"

    metrics = Path(args.metrics) if args.metrics else find_latest_metrics(RESULTS_DIR)
    history = Path(args.history) if args.history else DEFAULT_HISTORY
    metrics_arg = str(metrics) if metrics else str(RESULTS_DIR / "metrics.json")  # absent -> placeholders
    if not (metrics and metrics.is_file()):
        print("note: no Metrics_Report found; metric cells are TODO(run harness)")
    if not history.is_file():
        print("note: no Run_History_File found; hidden-set statement is a placeholder")

    spec = ["--spec-dir", args.spec_dir] if args.spec_dir else []
    tasks = ["--tasks-file", args.tasks_file] if args.tasks_file else []
    reqs = ["--requirements-file", args.requirements_file] if args.requirements_file else []
    out = ["--output", str(out_dir)]
    findings = evidence / "findings.json"

    # (name, main, argv, files it owns)
    steps: list[tuple[str, Callable[[list[str]], int], list[str]]] = [
        ("discovery", da.main, ["--input", args.dev_tickets, "--output", str(evidence)]),  # findings live in evidence, not submission
        ("stage1", stage1.main, ["--input", args.dev_tickets, "--evidence-dir", str(evidence)] + out),
        ("stage2", stage2_prd.main, ["--findings", str(findings)] + spec + out),
        ("stage3", stage3_prompts.main, spec + out),
        ("stage4", stage4_sprint.main, tasks + spec + out),
        ("stage5", stage5_revision_log.main,
         ["--prd-file", str(out_dir / stage5_revision_log.PRD_RELATIVE.name)] + reqs + out),
        ("governance", governance.main, (["--metrics", str(metrics)] if metrics and metrics.is_file() else []) + out),
        ("effort_log", effort_log.main, out),
        ("report_skeleton", report_skeleton.main,
         ["--metrics", metrics_arg, "--history", str(history), "--findings", str(findings)] + out),
        ("video_outline", video_outline.main, ["--metrics", metrics_arg] + out),
        ("final_checklist", final_checklist.main, out),
    ]

    failures: list[str] = []
    for name, fn, step_argv in steps:
        rc, err = _run(name, fn, step_argv)
        if rc == 0:
            continue
        if MARKER_WARNING in err and "error:" not in err:
            continue  # user-owned file without markers: left untouched, not a precondition failure
        reason = next((ln[len("error:"):].strip() for ln in err.splitlines() if ln.startswith("error:")),
                      f"exit status {rc}")
        failures.append(f"{name}: {reason}")

    print("TODO(user) markers per generated file:")
    if out_dir.is_dir():
        for p in sorted(out_dir.rglob("*")):
            if p.is_file() and p.suffix in {".md", ".json"}:
                n = count_todo_markers(p.read_text(encoding="utf-8", errors="replace"))
                print(f"  {p.relative_to(out_dir).as_posix()}: {n}")

    if failures:
        for f in failures:
            print(f"error: generator precondition failed - {f}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
