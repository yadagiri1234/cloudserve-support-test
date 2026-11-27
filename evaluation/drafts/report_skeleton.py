"""Report skeleton draft generator (Requirements 26, 35).

    python -m evaluation.drafts.report_skeleton [--metrics PATH] [--findings PATH]
        [--history PATH] [--hidden-set-filename NAME] [--attribution PATH] [--output DIR]

Writes ``report_skeleton.md`` through ``write_draft``. The ten sections follow the Submission
Guide order and are followed by the appendices list. Evidence and metric values are copied
unaltered from the Metrics_Report and the Findings_File, each beside its source file and its
Evidence_ID or metric name. Interpretation, limitation and conclusion prose is ``TODO(user)``.
When no Metrics_Report exists, every metric placeholder is ``TODO(run harness)`` and the exit
status is 0.

The page ranges come only from ``REPORT_TOTAL_PAGE_RANGE`` and ``REPORT_SECTION_PAGE_RANGES``.
They are deliverable-format properties of the report, not a project schedule.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any, Iterable, Mapping

from evaluation.drafts.common import cite, todo, write_draft

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_NAME = "report_skeleton.md"
DEFAULT_METRICS = ROOT / "evaluation" / "results" / "metrics.json"
DEFAULT_FINDINGS = ROOT / "docs" / "evidence" / "findings.json"
DEFAULT_HISTORY = ROOT / "evaluation" / "results" / "run_history.jsonl"
DEFAULT_ATTRIBUTION = ROOT / "docs" / "ATTRIBUTION.md"
DEFAULT_HIDDEN_SET_FILENAME = "hidden_tickets.json"

METRICS_FILE = "metrics.json"
FINDINGS_FILE = "findings.json"
HISTORY_FILE = "run_history.jsonl"
ATTRIBUTION_FILE = "ATTRIBUTION.md"

PLACEHOLDER = "TODO(run harness)"
NO_HIDDEN_RUN = "no hidden-set run recorded"
FORMAT_LABEL = "Deliverable-format property"
CAUTION_STEM = "the figures above should be treated with caution because"

# Submission Guide, Part two (Requirements 35.9, 35.10).
REPORT_TOTAL_PAGE_RANGE = (20, 30)  # pages, excluding appendices; appendices are unlimited
REPORT_SECTION_PAGE_RANGES = {
    "executive summary": (1, 1),
    "the problem": (2, 3),
    "discovery findings": (3, 4),
    "requirements": (2, 3),
    "architecture and design": (3, 4),
    "implementation": (2, 3),
    "evaluation": (3, 4),
    "governance and risk": (2, 3),
    "the requirements revision": (1, 2),
    "conclusions": (1, 2),
}

SECTION_TITLES = {
    "executive summary": "Executive summary",
    "the problem": "The problem",
    "discovery findings": "Discovery findings",
    "requirements": "Requirements",
    "architecture and design": "Architecture and design",
    "implementation": "Implementation",
    "evaluation": "Evaluation",
    "governance and risk": "Governance and risk",
    "the requirements revision": "The requirements revision",
    "conclusions": "Conclusions",
}

APPENDICES = (
    ("A", "Filled stage workbooks", "docs/submission/stage_1_discovery.md to stage_5_prd_revision_log.md"),
    ("B", "Prompt register", "prompts/REGISTER.md"),
    ("C", "Discovery evidence tables", "docs/evidence/findings.md"),
    ("D", "Full result tables", "evaluation/results/metrics.md and per_ticket.csv"),
    ("E", "Code listings", "src/ and evaluation/"),
)

# Evidence keys for the problem and discovery sections (Evidence_IDs come from the Findings_File).
PROBLEM_KEYS = (
    "answerable_from_docs_share", "baseline.overall.escalation_rate", "baseline.overall.fcr_rate",
    "baseline.overall.mean_csat", "baseline.overall.mean_resolution_time_minutes",
    "baseline.overall.repeat_contact_rate", "expected_route_share.auto_respond",
    "expected_route_share.escalate", "must_not_auto_respond_share",
)
DISCOVERY_KEY_PREFIXES = ("channel_share.", "customer_tier_share.", "language_fluency_share.",
                          "urgency_share.")
GOVERNANCE_METRICS = ("pii_in_outbound_answers", "cross_group_variation_pp", "calibration_error_pp",
                      "decision_log_completeness_pct", "hallucination_rate_pct", "citation_accuracy_pct")


# ---------------------------------------------------------------- helpers

def page_range_text(rng: tuple[int, int]) -> str:
    lo, hi = rng
    if lo == hi:
        return f"{lo} page" if lo == 1 else f"{lo} pages"
    return f"{lo} to {hi} pages"


def _cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _heading(index: int, key: str) -> str:
    rng = page_range_text(REPORT_SECTION_PAGE_RANGES[key])
    return f"## {index}. {SECTION_TITLES[key]} ({FORMAT_LABEL}: {rng})"


def _prose(*fields: str) -> list[str]:
    return [f"- {todo(f)}" for f in fields] + [""]


def _statistics(findings: Any) -> list[Mapping[str, Any]]:
    if isinstance(findings, Mapping):
        findings = findings.get("statistics") or []
    return [s for s in (findings or []) if isinstance(s, Mapping)]


def _claims(findings: Any) -> list[Mapping[str, Any]]:
    if isinstance(findings, Mapping):
        return [c for c in (findings.get("interview_claims") or []) if isinstance(c, Mapping)]
    return []


def _evidence_rows(items: Iterable[Mapping[str, Any]]) -> list[list[object]]:
    rows = []
    for s in items:
        rows.append([s.get("evidence_id", ""), s.get("key", ""), s.get("value", ""),
                     s.get("ticket_count", ""), "LOW-SAMPLE" if s.get("low_sample") else "no",
                     cite(FINDINGS_FILE, str(s.get("evidence_id", "")))])
    return rows


EVIDENCE_HEADER = ["Evidence_ID", "Key", "Value", "Tickets", "Low sample", "Source"]


def _targets(metrics_report: Mapping[str, Any] | None) -> dict[str, Mapping[str, Any]]:
    """Target rows keyed by metric name. Names and targets are known without a report."""
    report_targets = (metrics_report or {}).get("targets") if isinstance(metrics_report, Mapping) else None
    if isinstance(report_targets, Mapping) and report_targets:
        return {str(k): v for k, v in report_targets.items() if isinstance(v, Mapping)}
    try:
        from evaluation.report import compare_targets
        names = compare_targets({}, {})
    except Exception:  # pragma: no cover - the target list is only a convenience
        names = {}
    return {k: {"target": v.get("target")} for k, v in names.items()}


def _figure_rows(targets: Mapping[str, Mapping[str, Any]], names: Iterable[str],
                 has_report: bool) -> list[list[object]]:
    rows = []
    for name in names:
        t = targets.get(name)
        if t is None:
            continue
        if has_report and "achieved" in t:
            rows.append([name, t.get("achieved"), t.get("target"), t.get("status"),
                         cite(METRICS_FILE, f"targets.{name}")])
        else:
            rows.append([name, PLACEHOLDER, t.get("target", PLACEHOLDER), PLACEHOLDER,
                         cite(METRICS_FILE, f"targets.{name}")])
    return rows


FIGURE_HEADER = ["Metric", "Measured figure", "Target", "Met or not met", "Source"]


# ---------------------------------------------------------------- hidden-set statement

def hidden_set_entries(run_history: Iterable[Mapping[str, Any]], hidden_set_filename: str) -> list[Mapping[str, Any]]:
    name = Path(str(hidden_set_filename)).name
    return [e for e in (run_history or []) if isinstance(e, Mapping) and e.get("input_file") == name]


def hidden_set_statement(run_history: Iterable[Mapping[str, Any]], hidden_set_filename: str) -> list[str]:
    entries = hidden_set_entries(run_history, hidden_set_filename)
    name = Path(str(hidden_set_filename)).name
    lines = [f"**Hidden-set statement** ({cite(HISTORY_FILE, f'input_file = {name}')}):", ""]
    if not entries:
        return lines + [NO_HIDDEN_RUN, ""]
    stamps = [str(e.get("run_timestamp_utc", "")) for e in entries]
    lines.append(f"- Run count: {len(entries)}")
    lines.append(f"- First run (UTC): {stamps[0]}")
    lines.append(f"- Last run (UTC): {stamps[-1]}")
    lines += [f"- Run {i} (UTC): {s}" for i, s in enumerate(stamps, 1)]
    return lines + [""]


# ---------------------------------------------------------------- attribution

def read_attribution_tools(path: str | Path) -> list[str]:
    """Tool names in the model-generated-code table of ``docs/ATTRIBUTION.md``, in order, unique."""
    p = Path(path)
    if not p.is_file():
        return []
    tools: list[str] = []
    in_section = False
    tool_col: int | None = None
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_section = "model-generated" in line.lower()
            tool_col = None
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if tool_col is None:
            if "Tool" in cells:
                tool_col = cells.index("Tool")
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if tool_col < len(cells):
            name = re.sub(r"\s*\(.*?\)\s*", " ", cells[tool_col]).strip()
            if name and name not in tools:
                tools.append(name)
    return tools


# ---------------------------------------------------------------- sections

def _section_list() -> list[str]:
    lines = ["## Section list", ""]
    for i, key in enumerate(REPORT_SECTION_PAGE_RANGES, 1):
        lines.append(f"{i}. {SECTION_TITLES[key]}")
    lines += ["", f"Appendices follow section {len(REPORT_SECTION_PAGE_RANGES)}.", "",
              f"{FORMAT_LABEL}: total length {page_range_text(REPORT_TOTAL_PAGE_RANGE)} excluding "
              "appendices. Appendices are unlimited. These page counts describe the report format "
              "the Submission Guide asks for.", ""]
    return lines


def _executive_summary(i: int) -> list[str]:
    return [_heading(i, "executive summary"), ""] + _prose(
        "the problem in one paragraph", "what you built", "what it achieved",
        "the single most important caveat")


def _problem(i: int, findings: Any) -> list[str]:
    lines = [_heading(i, "the problem"), ""]
    wanted = {s.get("key"): s for s in _statistics(findings)}
    rows = _evidence_rows(wanted[k] for k in PROBLEM_KEYS if k in wanted)
    if rows:
        lines += ["Baseline figures measured on the development tickets:", ""]
        lines += _table(EVIDENCE_HEADER, rows) + [""]
    else:
        lines += [f"{todo('baseline figures: no Findings_File available')}", ""]
    return lines + _prose("what CloudServe asked for", "what discovery revealed",
                          "the gap between the two")


def _discovery(i: int, findings: Any) -> list[str]:
    lines = [_heading(i, "discovery findings"), ""]
    claims = _claims(findings)
    if claims:
        lines += ["Interview claims checked against the tickets:", ""]
        lines += _table(["Evidence_ID", "Claim", "Source interview", "Value", "Tickets", "Source"],
                        [[c.get("evidence_id", ""), c.get("claim_text", ""), c.get("source_interview", ""),
                          c.get("value", ""), c.get("ticket_count", ""),
                          cite(FINDINGS_FILE, str(c.get("evidence_id", "")))] for c in claims]) + [""]
    shares = [s for s in _statistics(findings)
              if str(s.get("key", "")).startswith(DISCOVERY_KEY_PREFIXES)]
    if shares:
        lines += ["Population shares:", ""]
        lines += _table(EVIDENCE_HEADER, _evidence_rows(shares)) + [""]
    if not claims and not shares:
        lines += [todo("discovery figures: no Findings_File available"), ""]
    lines += ["The full tables belong in the appendices (Appendix C).", ""]
    return lines + _prose("the two or three findings that changed the design",
                          "interpretation of the discovery figures")


def _requirements(i: int) -> list[str]:
    return [_heading(i, "requirements"), ""] + _prose(
        "how the requirements followed from the findings (cite the requirement identifiers)",
        "limitations of the requirements")


def _architecture(i: int) -> list[str]:
    return [_heading(i, "architecture and design"), ""] + _prose(
        "the system as built", "the alternatives you considered", "why you chose as you did")


def _implementation(i: int, metrics_report: Mapping[str, Any] | None) -> list[str]:
    lines = [_heading(i, "implementation"), ""]
    run = (metrics_report or {}).get("run") if isinstance(metrics_report, Mapping) else None
    run = run if isinstance(run, Mapping) else {}
    rows = []
    for field in ("system_version", "ticket_count", "input_file"):
        rows.append([field, run.get(field, PLACEHOLDER) if run else PLACEHOLDER,
                     cite(METRICS_FILE, f"run.{field}")])
    lines += _table(["Run field", "Value", "Source"], rows) + [""]
    return lines + _prose("how it was built", "what was difficult", "what you would restructure")


def _render_mapping(value: Any) -> str:
    if isinstance(value, Mapping):
        return "; ".join(f"{k}: {v}" for k, v in value.items()) or PLACEHOLDER
    return PLACEHOLDER if value in (None, "") else str(value)


def _evaluation(i: int, metrics_report: Mapping[str, Any] | None, has_report: bool,
                run_history: Iterable[Mapping[str, Any]], hidden_set_filename: str) -> list[str]:
    lines = [_heading(i, "evaluation"), ""]
    run = (metrics_report or {}).get("run") if has_report else None
    run = run if isinstance(run, Mapping) else {}
    lines += ["**Run configuration**", ""]
    lines += _table(["Field", "Value", "Source"], [
        ["Run mode", run.get("run_mode", PLACEHOLDER) if run else PLACEHOLDER, cite(METRICS_FILE, "run.run_mode")],
        ["Providers", _render_mapping(run.get("providers")) if run else PLACEHOLDER, cite(METRICS_FILE, "run.providers")],
        ["Models", _render_mapping(run.get("models")) if run else PLACEHOLDER, cite(METRICS_FILE, "run.models")],
        ["Prompt versions", _render_mapping(run.get("prompt_versions")) if run else PLACEHOLDER,
         cite(METRICS_FILE, "run.prompt_versions")],
    ]) + [""]
    targets = _targets(metrics_report if has_report else None)
    lines += ["**Measured figures against targets**", ""]
    if has_report:
        lines += ["Figures, targets and the met or not-met mark are copied from the Metrics_Report without "
                  "rewording.", ""]
    else:
        lines += ["No Metrics_Report exists. Run the harness, then regenerate this file.", ""]
    lines += _table(FIGURE_HEADER, _figure_rows(targets, targets.keys(), has_report)) + [""]
    lines += hidden_set_statement(run_history, hidden_set_filename)
    lines += _prose("method and data used for each figure", "interpretation of the results",
                    "what you did not measure")
    lines += [f"- {todo('limitations: complete the sentence')}: {CAUTION_STEM} ...", ""]
    return lines


def _governance(i: int, metrics_report: Mapping[str, Any] | None, has_report: bool) -> list[str]:
    lines = [_heading(i, "governance and risk"), ""]
    targets = _targets(metrics_report if has_report else None)
    rows = _figure_rows(targets, GOVERNANCE_METRICS, has_report)
    if rows:
        lines += _table(FIGURE_HEADER, rows) + [""]
    lines += ["Register, fairness audit and incident procedure drafts: `docs/submission/`.", ""]
    return lines + _prose("risk register summary", "fairness audit interpretation",
                          "decision logging and incident procedure")


def _revision(i: int) -> list[str]:
    return [_heading(i, "the requirements revision"), "",
            "Source: `docs/submission/stage_5_prd_revision_log.md`.", ""] + _prose(
        "what changed", "what prompted it", "what it taught you")


def _conclusions(i: int) -> list[str]:
    return [_heading(i, "conclusions"), ""] + _prose(
        "what you would do next", "what remains uncertain", "conclusion")


def _appendices() -> list[str]:
    lines = ["## Appendices", "", f"{FORMAT_LABEL}: appendices are unlimited and do not count towards "
             "the total length.", ""]
    lines += _table(["Appendix", "Content", "Where to find it"], [list(a) for a in APPENDICES])
    return lines + [""]


def _ai_declaration(tools: list[str]) -> list[str]:
    lines = ["## Declaration of AI tool use", ""]
    lines += [f"Tools named in `{ATTRIBUTION_FILE}`:", ""]
    lines += [f"- {t}" for t in tools] if tools else [f"- {todo('tools: none found in the Attribution_File')}"]
    lines += ["", f"- {todo('AI tool use declaration')}", ""]
    return lines


def generate_report_skeleton(metrics_report: dict | None, findings: Any,
                             run_history: list[dict], hidden_set_filename: str,
                             attribution_tools: list[str]) -> str:
    """Return the report skeleton as Markdown (no banner; ``write_draft`` adds it).

    ``findings`` is the Findings_File content (its dict, or its ``statistics`` list) or ``None``.
    The page ranges come from the module constants only.
    """
    has_report = isinstance(metrics_report, Mapping) and bool(metrics_report)
    lines = ["# Report Skeleton", ""]
    lines += _section_list()
    lines += _executive_summary(1)
    lines += _problem(2, findings)
    lines += _discovery(3, findings)
    lines += _requirements(4)
    lines += _architecture(5)
    lines += _implementation(6, metrics_report if has_report else None)
    lines += _evaluation(7, metrics_report if has_report else None, has_report,
                         run_history or [], hidden_set_filename)
    lines += _governance(8, metrics_report if has_report else None, has_report)
    lines += _revision(9)
    lines += _conclusions(10)
    lines += _appendices()
    lines += _ai_declaration(list(attribution_tools or []))
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def load_run_history(path: Path) -> list[dict]:
    entries: list[dict] = []
    if not path.is_file():
        return entries
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except ValueError:
            continue
        if isinstance(obj, dict):
            entries.append(obj)
    return entries


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.report_skeleton")
    ap.add_argument("--metrics", default=str(DEFAULT_METRICS))
    ap.add_argument("--findings", default=str(DEFAULT_FINDINGS))
    ap.add_argument("--history", default=str(DEFAULT_HISTORY))
    ap.add_argument("--hidden-set-filename", default=DEFAULT_HIDDEN_SET_FILENAME)
    ap.add_argument("--attribution", default=str(DEFAULT_ATTRIBUTION))
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    metrics = _load_json(Path(args.metrics))
    if not isinstance(metrics, dict):
        metrics = None
        print(f"note: no Metrics_Report at {args.metrics}; metric placeholders are {PLACEHOLDER}",
              file=sys.stderr)
    findings = _load_json(Path(args.findings))
    if findings is None:
        print(f"note: no Findings_File at {args.findings}", file=sys.stderr)
    history = load_run_history(Path(args.history))
    tools = read_attribution_tools(args.attribution)

    body = generate_report_skeleton(metrics, findings, history, args.hidden_set_filename, tools)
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
