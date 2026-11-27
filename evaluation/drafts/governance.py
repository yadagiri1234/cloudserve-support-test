"""Governance draft generators (Requirements 26.2, 26.4, 26.6, 33.1-33.9).

    python -m evaluation.drafts.governance [--metrics PATH | --results-dir DIR] [--output DIR]

Writes ``risk_register.md``, ``fairness_audit.md``, ``incident_procedure.md``,
``kill_switch_answers.md`` and ``declaration.md`` through ``write_draft``.

* The risk register ties each risk to controls that exist in ``src/`` or the Prompt_Register.
  ``build_control_index`` scans the real files; ``generate_risk_register`` raises
  ``MissingControlError`` when a mapped control is absent, and the CLI exits non-zero naming it.
* The fairness audit copies figures from the latest Metrics_Report without altering them.
* Likelihood and impact carry the Suggestion_Label. Owners, roles, timings, explanations and
  the declaration statements are ``TODO(user)``.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any, Iterable

from evaluation.drafts.common import cite, suggestion, todo, write_draft

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_FILES = {
    "risk": "risk_register.md",
    "fairness": "fairness_audit.md",
    "incident": "incident_procedure.md",
    "kill_switch": "kill_switch_answers.md",
    "declaration": "declaration.md",
}
NO_REPORT = "TODO(run harness)"
METRICS_NAME = "metrics.json"

# requirement id (1-38) -> primary source module(s), repo-relative, joined by " + ".
# Used by evaluation/drafts/traceability_check.py (Requirements 20.5-20.7).
REQUIREMENT_SOURCE_MODULES: dict[int, str] = {
    1: "requirements.txt + src/config.py",
    2: "src/ingest.py",
    3: "src/classify.py",
    4: "src/retrieve.py",
    5: "src/route.py",
    6: "src/generate.py",
    7: "src/guardrails.py",
    8: "src/logging_store.py",
    9: "src/llm_providers.py",
    10: "src/classify.py + src/generate.py",
    11: "src/pipeline.py",
    12: "src/kill_switch.py",
    13: "src/api.py",
    14: "src/metrics.py + grafana/dashboard.json",
    15: "evaluation/harness.py",
    16: "evaluation/metrics_calc.py",
    17: "src/prompts.py",
    18: ".github/workflows/ci.yml",
    19: "evaluation/report.py",
    20: "evaluation/drafts/traceability_check.py",
    21: "evaluation/run_history.py",
    22: "scripts/repo_scan.py",
    23: "docs/ATTRIBUTION.md",
    24: "scripts/rehearse_clean_checkout.py",
    25: "src/generate.py + src/guardrails.py",
    26: "evaluation/drafts/common.py",
    27: "evaluation/discovery_analysis.py",
    28: "evaluation/drafts/stage1.py",
    29: "evaluation/drafts/stage2_prd.py",
    30: "evaluation/drafts/stage3_prompts.py",
    31: "evaluation/drafts/stage4_sprint.py",
    32: "evaluation/drafts/stage5_revision_log.py",
    33: "evaluation/drafts/governance.py",
    34: "evaluation/drafts/effort_log.py",
    35: "evaluation/drafts/report_skeleton.py",
    36: "evaluation/drafts/video_outline.py",
    37: "evaluation/check_submission.py",
    38: "evaluation/drafts/final_checklist.py",
}

# risk id -> (control identifiers joined by " + ", requirement identifiers)
RISK_CONTROL_MAP = {
    "R-01": ("confidence_floor_guardrail + routing_threshold", "Requirement 7.8, 5.4"),
    "R-02": ("pii_guardrail", "Requirement 7.4"),
    "R-03": ("instruction_integrity_guardrail", "Requirement 7.6"),
    "R-04": ("fairness_reporting", "Requirement 19"),
    "R-05": ("retrieval_empty_result_escalation", "Requirement 4.4, 4.5"),
    "R-06": ("provider_fallback_offline_mode", "Requirement 9.4, 9.5, 10"),
    "R-07": ("latency_histogram_metrics", "Requirement 14.3"),
    "R-08": ("response_cache + llm_max_retries", "Requirement 9.6, 9.7"),
}

RISK_TITLES = {
    "R-01": "The system answers confidently and incorrectly",
    "R-02": "Private data appears in an outbound response",
    "R-03": "A customer's input is treated as an instruction",
    "R-04": "Some customer groups receive worse answers",
    "R-05": "The documentation the system relies on goes stale",
    "R-06": "The model provider becomes unavailable",
    "R-07": "Latency degrades under load",
    "R-08": "Costs rise unexpectedly with volume",
}

# control id -> (what the control is, [(file relative to ROOT, regex that must match)])
CONTROL_CHECKS: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "confidence_floor_guardrail": (
        "confidence-floor Guardrail `check_confidence_floor` in `src/guardrails.py`, plus the "
        "grounding Guardrail `check_grounding` that blocks unsupported claims",
        [("src/guardrails.py", r"def check_confidence_floor"), ("src/guardrails.py", r"def check_grounding")],
    ),
    "routing_threshold": (
        "Routing_Threshold `CONFIDENCE_THRESHOLD` in `src/config.py`, applied by `route()` in "
        "`src/route.py` (rule 5 escalates below it; rule 4 escalates a missing confidence)",
        [("src/config.py", r"CONFIDENCE_THRESHOLD"), ("src/route.py", r"def route\b"),
         ("src/route.py", r"confidence below threshold")],
    ),
    "pii_guardrail": (
        "PII detection `detect_pii` in `src/pii.py` and the PII Guardrail `check_pii` in "
        "`src/guardrails.py`, which blocks and escalates",
        [("src/pii.py", r"def detect_pii"), ("src/guardrails.py", r"def check_pii")],
    ),
    "instruction_integrity_guardrail": (
        "instruction-integrity Guardrail `check_instruction_integrity` in `src/guardrails.py`, "
        "plus the fenced `<customer_ticket>` data block in `src/generate.py`, `src/classify.py` "
        "and prompts PR-01 and PR-03 of `prompts/REGISTER.md`",
        [("src/guardrails.py", r"def check_instruction_integrity"),
         ("src/generate.py", r"<customer_ticket>"), ("src/classify.py", r"<customer_ticket>"),
         ("prompts/REGISTER.md", r"PR-03 v\d"), ("prompts/REGISTER.md", r"PR-01 v\d")],
    ),
    "fairness_reporting": (
        "group fairness reporting `build_fairness` in `evaluation/report.py` (tier, region and "
        "language fluency, flagged at 5 percentage points)",
        [("evaluation/report.py", r"def build_fairness")],
    ),
    "retrieval_empty_result_escalation": (
        "Corpus retrieval `Retriever` in `src/retrieve.py` with a minimum relevance score "
        "(`min_score_for` in `src/pipeline.py`), and the escalation in `route()` when no passage "
        "is retrieved",
        [("src/retrieve.py", r"class Retriever"), ("src/pipeline.py", r"def min_score_for"),
         ("src/config.py", r"RETRIEVAL_MIN_SCORE"), ("src/route.py", r"if not passages")],
    ),
    "provider_fallback_offline_mode": (
        "provider fallback (`fallback_provider`) and Offline_Mode (`OfflineModeError`, "
        "`_refresh_mode`) in `src/llm_providers.py`, with the `offline_mode_active` gauge",
        [("src/llm_providers.py", r"fallback_provider"), ("src/llm_providers.py", r"class OfflineModeError"),
         ("src/llm_providers.py", r"def _refresh_mode"), ("src/metrics.py", r"offline_mode_active")],
    ),
    "latency_histogram_metrics": (
        "`ticket_processing_seconds` latency histogram (`LATENCY` in `src/metrics.py`), observed "
        "per ticket in `src/pipeline.py` and exposed on `GET /metrics`",
        [("src/metrics.py", r"LATENCY\s*=\s*Histogram"), ("src/pipeline.py", r"LATENCY\.observe"),
         ("src/api.py", r'"/metrics"')],
    ),
    "response_cache": (
        "response cache (`ENABLE_RESPONSE_CACHE` in `src/config.py`, `_cache` in "
        "`src/llm_providers.py`), which avoids repeat provider calls and cost",
        [("src/config.py", r"ENABLE_RESPONSE_CACHE"), ("src/llm_providers.py", r"self\._cache\b")],
    ),
    "llm_max_retries": (
        "provider retry limit `LLM_MAX_RETRIES` in `src/config.py`, enforced by `max_retries` in "
        "`src/llm_providers.py`",
        [("src/config.py", r"LLM_MAX_RETRIES"), ("src/llm_providers.py", r"self\.max_retries")],
    ),
}


class MissingControlError(Exception):
    """A control named in RISK_CONTROL_MAP is absent from src/ and the Prompt_Register."""

    def __init__(self, missing: Iterable[str]):
        self.missing = sorted(set(missing))
        super().__init__("risk control(s) not found in the code or Prompt_Register: "
                         + ", ".join(self.missing))


def mapped_controls() -> list[str]:
    seen: list[str] = []
    for controls, _ in RISK_CONTROL_MAP.values():
        for c in (x.strip() for x in controls.split("+")):
            if c and c not in seen:
                seen.append(c)
    return seen


def build_control_index(root: Path = ROOT) -> set[str]:
    """Control ids whose every (file, symbol) check is satisfied under ``root``."""
    index: set[str] = set()
    for control, (_, checks) in CONTROL_CHECKS.items():
        ok = True
        for rel, pattern in checks:
            p = Path(root) / rel
            try:
                text = p.read_text(encoding="utf-8")
            except OSError:
                ok = False
                break
            if not re.search(pattern, text):
                ok = False
                break
        if ok:
            index.add(control)
    return index


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


# ---------------------------------------------------------------- risk register

def generate_risk_register(control_index: set[str]) -> str:
    """Risk_Register_Draft body. Raises ``MissingControlError`` if any mapped control is absent."""
    missing = [c for c in mapped_controls() if c not in set(control_index)]
    if missing:
        raise MissingControlError(missing)
    rows = []
    for rid, (controls, reqs) in RISK_CONTROL_MAP.items():
        ids = [c.strip() for c in controls.split("+")]
        mitigation = "; ".join(f"`{c}`: {CONTROL_CHECKS[c][0]}" if c in CONTROL_CHECKS else f"`{c}`"
                               for c in ids) + f" ({reqs})"
        rows.append([rid, RISK_TITLES[rid],
                     suggestion("likelihood (low, medium or high)"),
                     suggestion("impact (low, medium or high)"),
                     mitigation, todo("owner")])
    lines = ["# Risk Register", "",
             "Risks R-01 to R-08 of the Governance Framework. Each mitigation names a control that "
             "this generator found in the code or the Prompt_Register.", ""]
    lines += _table(["ID", "Risk", "Likelihood", "Impact", "Mitigation in the system", "Owner"], rows)
    lines += ["", "Likelihood and impact are labelled suggestions. Owners are yours to name.", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- fairness audit

FAIRNESS_ROWS = (
    ("Enterprise customers", "customer_tier", ("enterprise",)),
    ("Small business customers", "customer_tier", ("business", "small_business", "small business")),
    ("Tickets in fluent English", "language_fluency", ("fluent",)),
    ("Tickets in non-fluent English", "language_fluency", ("non_fluent", "non-fluent")),
    ("Short tickets", "ticket_length", ("short",)),
    ("Long or complex tickets", "ticket_length", ("long", "long_or_complex", "complex")),
)
FAIRNESS_CELLS = (
    ("Tickets in segment", "ticket_count"),
    ("Resolution rate (%)", "resolution_rate"),
    ("Quality score (%)", "quality_score"),
    ("Variation from best (pp)", "variation_pp"),
)


def _is_missing(v: Any) -> bool:
    return v is None or (isinstance(v, str) and v.strip().lower() in ("", "not available", "n/a"))


def _find_segment(fairness: dict, dim: str, aliases: tuple[str, ...]) -> dict | None:
    segs = fairness.get(dim)
    if not isinstance(segs, list):
        return None
    for s in segs:
        if isinstance(s, dict) and str(s.get("segment", "")).strip().lower() in aliases:
            return s
    return None


def generate_fairness_audit(latest_metrics_report: dict | None) -> str:
    """Fairness_Audit_Draft body from the ``fairness`` block of the latest Metrics_Report."""
    header = ["Segment", *[c for c, _ in FAIRNESS_CELLS], "Explanation", "Source"]
    rows: list[list[object]] = []
    if latest_metrics_report is None:
        for label, _, _ in FAIRNESS_ROWS:
            rows.append([label, *[NO_REPORT] * len(FAIRNESS_CELLS), todo("explanation"), NO_REPORT])
    else:
        fairness = latest_metrics_report.get("fairness")
        fairness = fairness if isinstance(fairness, dict) else {}
        for label, dim, aliases in FAIRNESS_ROWS:
            seg = _find_segment(fairness, dim, aliases)
            cells: list[object] = []
            for cell_label, key in FAIRNESS_CELLS:
                value = seg.get(key) if seg else None
                if _is_missing(value):
                    cells.append(f"not available: {dim}[{'/'.join(aliases[:1])}].{key}")
                else:
                    cells.append(value)
            source = cite(METRICS_NAME, f"fairness.{dim}") if seg else f"not available: fairness.{dim}"
            rows.append([label, *cells, todo("explanation"), source])
    lines = ["# Fairness Audit", "",
             "Figures are copied unchanged from the latest Metrics_Report (`metrics.json`). "
             "Variation from best is the figure the report computes within the segment's own "
             "dimension (customer tier, language fluency, ticket length), in percentage points of "
             "resolution rate. The report segments customers by tier (`standard`, `business`, "
             "`enterprise`), so the small business row reads the `business` tier.", ""]
    lines += _table(header, rows)
    lines += [""]
    if latest_metrics_report is None:
        lines += ["No Metrics_Report was found. Run the harness, then regenerate this draft.", ""]
    else:
        flags = (latest_metrics_report.get("fairness") or {}).get("flags") if isinstance(
            latest_metrics_report.get("fairness"), dict) else None
        if isinstance(flags, list):
            lines += ["Dimensions flagged by the report as varying by 5 percentage points or more "
                      + cite(METRICS_NAME, "fairness.flags") + ":", ""]
            if flags:
                for f in flags:
                    segs = ", ".join(str(s) for s in f.get("segments", []))
                    low = f.get("low_sample_segments") or []
                    lines.append(f"- {f.get('dimension')}: {segs}, {f.get('variation_pp')} pp"
                                 + (f" (low sample: {', '.join(low)})" if low else ""))
            else:
                lines.append("- none")
            lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- incident procedure

def generate_incident_procedure() -> str:
    """Incident procedure draft: each step names the artefact or command that supports it."""
    steps = [
        ("1. Detect",
         "Watch `GET /metrics` (`kill_switch_active`, `guardrail_blocks_total`, `pii_detections_total`, "
         "`provider_failures_total`, `offline_mode_active`, `ticket_processing_seconds`) and `GET /health`. "
         "Requirement 14."),
        ("2. Activate the Kill_Switch",
         "Send `POST /admin/kill-switch` with the `ADMIN_TOKEN` header and body `{\"active\": true}`, or create "
         "the flag file at `KILL_SWITCH_PATH` (`storage/kill_switch.flag` by default). Every ticket then "
         "escalates. Requirement 12.1, 12.2."),
        ("3. Contain",
         "Confirm `kill_switch_active` is 1 on `GET /metrics`. Tickets are still ingested, classified and "
         "logged. Read the activation entry (timestamp, actor) in `KILL_SWITCH_AUDIT_PATH` "
         "(`storage/kill_switch_audit.log`). Requirement 12.3, 12.4, 12.7, 12.8."),
        ("4. Review Decision_Records",
         "Query the `decisions` table of the Decision_Log at `DECISIONS_DB_PATH` (`storage/decisions.db`) by "
         "`ticket_id` and `action_taken`, using `guardrail_results`, `prompt_version` and `reason` to "
         "reconstruct each automated decision. Requirement 8."),
        ("5. Customer remediation",
         "List the tickets whose `action_taken` was `auto_respond` while the fault was present, using the "
         "Decision_Log. Hand each one to a human agent through the escalation record from "
         "`build_escalation_record` in `src/route.py`."),
        ("6. Recovery",
         "Clear the flag file or send `POST /admin/kill-switch` with `{\"active\": false}`. Check "
         "`kill_switch_active` is 0 on `GET /metrics`, then run `python -m evaluation.harness --input "
         "data/validation_tickets.json --output <dir>` and compare the Metrics_Report with the previous one."),
    ]
    rows = [[name, what, todo("who does it"), todo("how long it should take")] for name, what in steps]
    lines = ["# Incident Procedure", "",
             "Each step names the artefact or command of the system that supports it. Roles and "
             "durations are yours to enter.", ""]
    lines += _table(["Step", "What to do (artefact or command)", "Who does it", "How long it should take"], rows)
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- kill switch answers

def generate_kill_switch_answers() -> str:
    """Answers to the five Governance Framework kill switch questions, citing Requirement 12."""
    answers = [
        ("What is the mechanism?",
         "A file flag at `KILL_SWITCH_PATH` (`src/config.py`) or `POST /admin/kill-switch` in `src/api.py`. "
         "While either is active `route()` escalates every ticket with the reason that the Kill_Switch is "
         "active. Requirement 12.1, 12.2. The state is `kill_switch_active` on `GET /metrics` "
         "(Requirement 12.8)."),
        ("Who is authorised to use it?",
         "Anyone who can create or delete the flag file on the host, or who holds the `ADMIN_TOKEN` header "
         "value. A request without a valid token receives HTTP 401 and changes nothing. Requirement 12.6. "
         "Every change is audited with timestamp and actor. Requirement 12.7. Named people: "
         + todo("authorised users")),
        ("How long until it takes effect?",
         "The next ticket processed, within 5 seconds, with no restart. `is_active()` in "
         "`src/kill_switch.py` re-reads the file flag with a `stat` call on every check. Requirement 12.3. "
         "Test that verifies the 5-second propagation: the kill-switch property test of design.md "
         "Property 32 (task 7.15), which exercises Requirement 12.2, 12.4 and 12.5."),
        ("What happens to tickets in flight?",
         "The Kill_Switch is re-checked before the answer is released. A ticket in flight when it is "
         "activated is escalated. Requirement 12.5. Ingest, classification and logging continue. "
         "Requirement 12.4."),
        ("How is it tested?",
         "Property 32 (design.md) covers activation, in-flight tickets and logging. Property 33 covers "
         "invalid tokens (Requirement 12.6) and Property 34 covers audit entries (Requirement 12.7). "
         "Method details: " + todo("how you tested it")),
    ]
    lines = ["# Kill Switch Answers", "",
             "The five Governance Framework questions, answered from Requirement 12 and the "
             "kill switch code.", ""]
    lines += _table(["Question", "Answer"], [[q, a] for q, a in answers])
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- declaration

DECLARATION_STATEMENTS = (
    "This system must never ...",
    "The mechanism that enforces that is ...",
    "The most likely way it could still cause harm is ...",
    "We would not deploy this without first ...",
)


def generate_declaration() -> str:
    lines = ["# Declaration", "",
             "The four statements of the Governance Framework declaration. Write them last, in your own "
             "words.", ""]
    lines += _table(["Statement", "Your position"],
                    [[s, todo("declaration statement")] for s in DECLARATION_STATEMENTS])
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def find_latest_report(results_dir: Path) -> Path | None:
    """Newest ``metrics.json`` in ``results_dir`` or one level below it (by modification time)."""
    results_dir = Path(results_dir)
    if not results_dir.is_dir():
        return None
    found = list(results_dir.glob(METRICS_NAME)) + list(results_dir.glob(f"*/{METRICS_NAME}"))
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def load_report(path: Path) -> dict | None:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.governance")
    ap.add_argument("--metrics", default=None, help="path to a metrics.json Metrics_Report")
    ap.add_argument("--results-dir", default=str(ROOT / "evaluation" / "results"),
                    help="folder searched for the latest metrics.json when --metrics is absent")
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    ap.add_argument("--root", default=str(ROOT), help="repository root scanned for controls")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    try:
        register = generate_risk_register(build_control_index(Path(args.root)))
    except MissingControlError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    report_path = Path(args.metrics) if args.metrics else find_latest_report(Path(args.results_dir))
    report = None
    if report_path is not None:
        report = load_report(report_path)
        if report is None:
            print(f"error: cannot read Metrics_Report: {report_path}", file=sys.stderr)
            return 1
    else:
        print("note: no Metrics_Report found; fairness cells are TODO(run harness)", file=sys.stderr)

    bodies = {
        "risk": register,
        "fairness": generate_fairness_audit(report),
        "incident": generate_incident_procedure(),
        "kill_switch": generate_kill_switch_answers(),
        "declaration": generate_declaration(),
    }
    status = 0
    out_dir = Path(args.output)
    for key, body in bodies.items():
        out = out_dir / OUTPUT_FILES[key]
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            ok = write_draft(out, body)
        for x in w:
            print(f"warning: {x.message}", file=sys.stderr)
        if ok:
            print(f"wrote {out}")
        else:
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
