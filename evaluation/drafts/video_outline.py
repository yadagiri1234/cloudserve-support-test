"""Video outline draft generator (Requirements 26, 36).

    python -m evaluation.drafts.video_outline [--metrics PATH] [--output DIR]

Writes ``video_outline.md`` through ``write_draft``. The seven parts come in the order of the
Submission Guide. The minute ranges, the overall length and the live-demonstration minimum are
fixed module constants. They are never computed from the Metrics_Report, and each is rendered
with the label ``Deliverable-format property``. All spoken wording is ``todo("spoken wording")``.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

from evaluation.drafts.common import contains_schedule_content, todo, write_draft

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_NAME = "video_outline.md"
DEFAULT_METRICS = ROOT / "evaluation" / "results" / "metrics.json"
RUN_HARNESS = "TODO(run harness)"
LABEL = "Deliverable-format property"

VIDEO_TOTAL_MINUTES = (20, 2)        # target minutes, +/- tolerance (Requirement 36.7)
VIDEO_LIVE_DEMO_MINIMUM_MINUTES = 7  # Requirement 36.8
VIDEO_PART_MINUTE_RANGES = {         # Requirement 36.6
    "the problem": (0, 2),
    "what discovery told you": (2, 5),
    "the system": (5, 7),
    "the demonstration": (7, 14),
    "what the numbers say": (14, 17),
    "governance and risk": (17, 18),
    "what you would do next": (18, 20),
}

# Metric names as they appear in the Metrics_Report (evaluation/metrics_calc.py), in display order.
BUSINESS_FIGURES = ("fcr_pct", "mean_response_s", "median_response_s", "escalation_rate_pct", "csat_proxy")
TECHNICAL_FIGURES = ("classification_accuracy_pct", "precision_macro_pct", "retrieval_hit_rate_pct",
                     "latency_p50_s", "latency_p95_s", "availability_pct")
GOVERNANCE_FIGURES = ("decisions_logged", "pii_detections", "calibration_error_pp",
                      "hallucination_rate_pct", "citation_accuracy_pct")

# Demonstration items: (what to show, command or identifier, what to point at). The two ticket
# identifiers were chosen from an offline run of the pipeline over data/development_tickets.json.
DEMO_ITEMS = (
    ("A successful auto-response",
     "Start `python -m src.api`, then POST /tickets with the body of DEV-0001 "
     "(`curl -X POST http://127.0.0.1:8000/tickets -H \"Content-Type: application/json\" "
     "-d '{\"channel\": \"chat\", \"body\": \"<body of DEV-0001 from data/development_tickets.json>\"}'`)",
     "Ticket DEV-0001. The offline run auto-responded to it. Show the action, answer and citations."),
    ("An escalation",
     "Same API, POST /tickets with the body of DEV-0003 from data/development_tickets.json",
     "Ticket DEV-0003. The offline run escalated it. Show the action and the reason."),
    ("A Guardrail block",
     "`python -m pytest tests/test_acceptance.py -k test_a7 -v`",
     "tests/test_acceptance.py::test_a7_guardrail_blocks_engineered_answer and "
     "tests/test_acceptance.py::test_a7_pipeline_escalates_when_guardrail_blocks. They engineer an "
     "answer that leaks an email address, so the PII guardrail blocks it and the ticket is escalated. "
     "The same applies to a prompt-injection ticket you write yourself: say so only if you run it."),
    ("The unattended Harness run over the full evaluation set",
     "`python -m evaluation.harness --input data/validation_tickets.json --output evaluation/results/video_run`",
     "Show the console summary line, then metrics.md in the output directory. Use the full evaluation "
     "file you are submitting results for."),
)

RECORDING_CHECKLIST = (
    "You are on camera while you introduce yourself and at the close",
    "Audio is clearly audible throughout; test the recording setup before the full take",
    "Screen content is legible (large fonts, zoomed terminal and browser)",
    "Format is MP4 at 1080p or better",
    "File name is FirstnameLastname_Capstone_Video.mp4",
)

PART_NOTES = {
    "the problem": "Open with the problem, not the architecture.",
    "what discovery told you": "Cite the Evidence_IDs from the Stage 1 draft on screen.",
    "the system": "Show the pipeline and the Guardrails at a glance.",
    "what the numbers say": "Business, technical, then governance figures, as listed below.",
    "governance and risk": "Decision log, kill switch, human-agent route, known risks.",
    "what you would do next": "Your own judgement on next steps.",
}


def _heading(n: int, name: str) -> str:
    lo, hi = VIDEO_PART_MINUTE_RANGES[name]
    return f"## {n}. {name.capitalize()} ({LABEL}: minutes {lo} to {hi})"


def _figure(report: dict | None, section: str, name: str) -> str:
    block = report.get(section) if isinstance(report, dict) else None
    if not isinstance(block, dict) or name not in block:
        return RUN_HARNESS
    value = block[name]
    if isinstance(value, (dict, list)):
        return RUN_HARNESS
    return str(value)


def _figures(report: dict | None, section: str, names: tuple[str, ...]) -> list[str]:
    lines = [f"### {section.capitalize()} figures", ""]
    lines += [f"- `{n}`: {_figure(report, section, n)}" for n in names]
    return lines + [""]


def generate_video_outline(metrics_report: dict | None) -> str:
    """Return the video outline as Markdown (no banner; ``write_draft`` adds it)."""
    centre, tol = VIDEO_TOTAL_MINUTES
    lines = [
        "# Video outline", "",
        f"- {LABEL}: overall video length of {centre} minutes, give or take {tol} minutes.",
        f"- {LABEL}: at least {VIDEO_LIVE_DEMO_MINIMUM_MINUTES} minutes of the video show the "
        "System running live on real tickets.",
        "",
    ]
    names = list(VIDEO_PART_MINUTE_RANGES)
    for i, name in enumerate(names, start=1):
        lines += [_heading(i, name), ""]
        if name in PART_NOTES:
            lines += [PART_NOTES[name], ""]
        if name == "the demonstration":
            for j, (what, cmd, note) in enumerate(DEMO_ITEMS, start=1):
                lines += [f"{j}. **{what}**", f"   - Command or ticket: {cmd}", f"   - Show: {note}"]
            lines.append("")
        if name == "what the numbers say":
            lines += _figures(metrics_report, "business", BUSINESS_FIGURES)
            lines += _figures(metrics_report, "technical", TECHNICAL_FIGURES)
            lines += _figures(metrics_report, "governance", GOVERNANCE_FIGURES)
        lines += [f"Spoken wording: {todo('spoken wording')}", ""]
    lines += ["## Recording requirements", ""]
    lines += [f"- [ ] {item}" for item in RECORDING_CHECKLIST]
    return "\n".join(lines) + "\n"


def load_metrics(path: Path) -> dict | None:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.video_outline")
    ap.add_argument("--metrics", default=str(DEFAULT_METRICS))
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    report = load_metrics(Path(args.metrics))
    if report is None:
        print(f"note: no usable Metrics_Report at {args.metrics}; figures are {RUN_HARNESS}",
              file=sys.stderr)
    body = generate_video_outline(report)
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
