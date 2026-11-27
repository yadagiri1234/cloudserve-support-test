"""Discovery analysis script (Requirement 27).

Computes measured Stage 1 evidence from the development tickets only and writes the
Findings_File as ``findings.json`` and ``findings.md``.

    python -m evaluation.discovery_analysis --input <dev tickets path> --output <dir>

The script refuses ``validation_tickets.json`` and the configured hidden evaluation file
by basename, before the file is opened. It reports measured values only and never states
whether an interview claim is confirmed. Output is deterministic: no randomness, no
wall-clock reads, and every list is sorted by its stable ``key``.

This module is standalone and imports nothing from ``evaluation.drafts``.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

NOT_AVAILABLE = "not available"
LOW_SAMPLE_THRESHOLD = 10
CLAIMS_VERSION = "1"

# Basenames discovery must never read. The hidden evaluation file name is configurable
# through HIDDEN_EVALUATION_FILE (comma-separated); the defaults cover the usual names.
VALIDATION_FILE_NAME = "validation_tickets.json"
DEFAULT_HIDDEN_FILE_NAMES = ("hidden_tickets.json", "hidden_evaluation_tickets.json", "hidden_test_tickets.json")
REFUSAL_MESSAGE = "discovery uses development data only"

DISTRIBUTION_FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("channel", ("channel",)),
    ("intent", ("labels", "intent")),
    ("urgency", ("labels", "urgency")),
    ("customer_tier", ("customer_tier",)),
    ("customer_region", ("customer_region",)),
    ("language_fluency", ("language_fluency",)),
)
SEGMENT_FIELDS: tuple[str, ...] = ("customer_tier", "customer_region", "language_fluency")

# metric name -> (field path, kind)
BASELINE_METRICS: tuple[tuple[str, tuple[str, ...], str], ...] = (
    ("fcr_rate", ("history", "first_contact_resolution"), "rate"),
    ("mean_resolution_time_minutes", ("history", "resolution_time_minutes"), "mean"),
    ("mean_csat", ("history", "csat_rating"), "mean"),
    ("escalation_rate", ("history", "escalated"), "rate"),
    ("repeat_contact_rate", ("history", "repeat_contact"), "rate"),
)


@dataclass
class Statistic:
    evidence_id: str
    key: str
    value: object
    ticket_count: int | None
    low_sample: bool
    missing_field: str | None


@dataclass
class ClaimStatistic(Statistic):
    claim_text: str = ""
    source_interview: str = ""


@dataclass(frozen=True)
class InterviewClaim:
    key: str
    claim_text: str
    source_interview: str
    measure: str  # name of the measurement function below


INTERVIEW_CLAIMS: tuple[InterviewClaim, ...] = (
    InterviewClaim(
        "interview_claim.sofia_known_answers",
        "7 of 10 tickets could be answered without looking anything up (answers already known)",
        "Sofia Restrepo (Tier One Support Agent)",
        "answerable_share",
    ),
    InterviewClaim(
        "interview_claim.sofia_repeats",
        "7 of 10 known issues are repeats",
        "Sofia Restrepo (Tier One Support Agent)",
        "repeat_share",
    ),
    InterviewClaim(
        "interview_claim.daniel_escalations_answerable",
        "About half of escalations could have been resolved by tier one with a documentation link",
        "Daniel Okonkwo (Tier Two Support Engineer)",
        "escalated_answerable_share",
    ),
    InterviewClaim(
        "interview_claim.sofia_non_fluent_csat",
        "Customers whose English is not their first language have the worst satisfaction scores",
        "Sofia Restrepo (Tier One Support Agent)",
        "csat_by_fluency",
    ),
)


# --- helpers ------------------------------------------------------------------------------

_MISSING = object()


def _get(ticket: dict, path: tuple[str, ...]) -> Any:
    cur: Any = ticket
    for part in path:
        if not isinstance(cur, dict) or part not in cur:
            return _MISSING
        cur = cur[part]
    return cur


def _field_name(path: tuple[str, ...]) -> str:
    return ".".join(path)


def _present(tickets: list[dict], path: tuple[str, ...]) -> list[tuple[dict, Any]]:
    """Tickets whose field exists and is not None, in file order."""
    out = []
    for t in tickets:
        v = _get(t, path)
        if v is not _MISSING and v is not None:
            out.append((t, v))
    return out


def _round(x: float) -> float:
    return round(x, 4)


def _stat(key: str, value: object, count: int | None, missing: str | None = None) -> Statistic:
    low = count is not None and count < LOW_SAMPLE_THRESHOLD
    return Statistic("", key, value, count, low, missing)


def _unavailable(key: str, field: str) -> Statistic:
    return Statistic("", key, NOT_AVAILABLE, None, False, field)


def _share(num: int, den: int) -> float | None:
    return _round(num / den) if den else None


def _sorted(stats: list[Statistic]) -> list[Statistic]:
    return sorted(stats, key=lambda s: s.key)


# --- compute functions ---------------------------------------------------------------------


def compute_distributions(tickets: list[dict]) -> list[Statistic]:
    """Count and share per value of channel, intent, urgency, tier, region, fluency."""
    stats: list[Statistic] = []
    for name, path in DISTRIBUTION_FIELDS:
        rows = _present(tickets, path)
        if not rows:
            stats.append(_unavailable(f"{name}_share", _field_name(path)))
            continue
        total = len(rows)
        counts: dict[str, int] = {}
        for _, v in rows:
            counts[str(v)] = counts.get(str(v), 0) + 1
        for val in sorted(counts):
            stats.append(_stat(f"{name}_share.{val}", _share(counts[val], total), counts[val]))
            stats.append(_stat(f"{name}_count.{val}", counts[val], counts[val]))
    return _sorted(stats)


def compute_outcome_shares(tickets: list[dict]) -> list[Statistic]:
    """answerable_from_docs share, expected_route split, must_not_auto_respond share."""
    stats: list[Statistic] = []
    for name, path in (
        ("answerable_from_docs_share", ("labels", "answerable_from_docs")),
        ("must_not_auto_respond_share", ("labels", "must_not_auto_respond")),
    ):
        rows = _present(tickets, path)
        if not rows:
            stats.append(_unavailable(name, _field_name(path)))
            continue
        true_n = sum(1 for _, v in rows if v is True)
        stats.append(_stat(name, _share(true_n, len(rows)), len(rows)))
    path = ("labels", "expected_route")
    rows = _present(tickets, path)
    if not rows:
        stats.append(_unavailable("expected_route_share", _field_name(path)))
    else:
        counts: dict[str, int] = {}
        for _, v in rows:
            counts[str(v)] = counts.get(str(v), 0) + 1
        for val in sorted(counts):
            stats.append(_stat(f"expected_route_share.{val}", _share(counts[val], len(rows)), counts[val]))
    return _sorted(stats)


def _metric(rows: list[tuple[dict, Any]], kind: str) -> float | None:
    if not rows:
        return None
    if kind == "rate":
        return _share(sum(1 for _, v in rows if v is True), len(rows))
    nums = [v for _, v in rows if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return _round(sum(nums) / len(nums)) if nums else None


def compute_history_baseline(tickets: list[dict]) -> list[Statistic]:
    """FCR, resolution time, CSAT, escalation and repeat-contact rates, overall and by segment."""
    stats: list[Statistic] = []
    for metric, path, kind in BASELINE_METRICS:
        rows = _present(tickets, path)
        if not rows:
            stats.append(_unavailable(f"baseline.overall.{metric}", _field_name(path)))
        else:
            stats.append(_stat(f"baseline.overall.{metric}", _metric(rows, kind), len(rows)))
    for seg in SEGMENT_FIELDS:
        seg_path = (seg,)
        seg_rows = _present(tickets, seg_path)
        if not seg_rows:
            stats.append(_unavailable(f"baseline.{seg}", seg))
            continue
        values = sorted({str(v) for _, v in seg_rows})
        for val in values:
            members = [t for t, v in seg_rows if str(v) == val]
            for metric, path, kind in BASELINE_METRICS:
                key = f"baseline.{seg}.{val}.{metric}"
                rows = _present(members, path)
                if not rows:
                    stats.append(_unavailable(key, _field_name(path)))
                else:
                    stats.append(_stat(key, _metric(rows, kind), len(rows)))
    return _sorted(stats)


def _measure_claim(tickets: list[dict], measure: str) -> tuple[object, int | None, str | None]:
    """Return (value, ticket_count, missing_field) for one claim measurement."""
    if measure == "answerable_share":
        path = ("labels", "answerable_from_docs")
        rows = _present(tickets, path)
        if not rows:
            return NOT_AVAILABLE, None, _field_name(path)
        return _share(sum(1 for _, v in rows if v is True), len(rows)), len(rows), None
    if measure == "repeat_share":
        path = ("history", "repeat_contact")
        rows = _present(tickets, path)
        if not rows:
            return NOT_AVAILABLE, None, _field_name(path)
        return _share(sum(1 for _, v in rows if v is True), len(rows)), len(rows), None
    if measure == "escalated_answerable_share":
        for path in (("history", "escalated"), ("labels", "answerable_from_docs")):
            if not _present(tickets, path):
                return NOT_AVAILABLE, None, _field_name(path)
        esc = [t for t in tickets if _get(t, ("history", "escalated")) is True]
        known = [t for t in esc if _get(t, ("labels", "answerable_from_docs")) not in (_MISSING, None)]
        if not known:
            return {"escalated_answerable_share": None}, 0, None
        n = sum(1 for t in known if _get(t, ("labels", "answerable_from_docs")) is True)
        return _share(n, len(known)), len(known), None
    if measure == "csat_by_fluency":
        for path in (("history", "csat_rating"), ("language_fluency",)):
            if not _present(tickets, path):
                return NOT_AVAILABLE, None, _field_name(path)
        groups: dict[str, list[float]] = {}
        for t in tickets:
            f = _get(t, ("language_fluency",))
            c = _get(t, ("history", "csat_rating"))
            if f in (_MISSING, None) or c in (_MISSING, None) or isinstance(c, bool):
                continue
            groups.setdefault(str(f), []).append(c)
        means = {k: _round(sum(v) / len(v)) for k, v in sorted(groups.items())}
        counts = {k: len(v) for k, v in sorted(groups.items())}
        lowest = sorted(means.items(), key=lambda kv: (kv[1], kv[0]))[0][0] if means else None
        total = sum(counts.values())
        return {"mean_csat_by_fluency": means, "ticket_count_by_fluency": counts, "lowest_mean_csat_segment": lowest}, total, None
    raise ValueError(f"unknown claim measure: {measure}")


def test_interview_claims(tickets: list[dict], claims: list[InterviewClaim] | tuple[InterviewClaim, ...] = INTERVIEW_CLAIMS) -> list[Statistic]:
    """Measure each claim. Reports values only; no verdict is produced."""
    out: list[Statistic] = []
    for c in claims:
        value, count, missing = _measure_claim(tickets, c.measure)
        low = count is not None and count < LOW_SAMPLE_THRESHOLD
        out.append(ClaimStatistic("", c.key, value, count, low, missing, c.claim_text, c.source_interview))
    return sorted(out, key=lambda s: s.key)


test_interview_claims.__test__ = False  # not a pytest test despite the name (design-mandated)


def assign_evidence_ids(stats: list[Statistic]) -> list[Statistic]:
    """Sort by key and assign EV-01, EV-02, ... sequentially (EV-001 once past 99)."""
    ordered = sorted(stats, key=lambda s: s.key)
    width = max(2, len(str(len(ordered))))
    return [replace(s, evidence_id=f"EV-{i:0{width}d}") for i, s in enumerate(ordered, start=1)]


# --- input guard, rendering, CLI -----------------------------------------------------------


def _hidden_names() -> set[str]:
    names = {n.lower() for n in DEFAULT_HIDDEN_FILE_NAMES}
    configured = os.environ.get("HIDDEN_EVALUATION_FILE", "")
    names.update(n.strip().lower() for n in configured.split(",") if n.strip())
    return names


def is_forbidden_input(path: str) -> bool:
    """Pure basename comparison; never opens the file."""
    base = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return base == VALIDATION_FILE_NAME or base in _hidden_names()


def _stat_dict(s: Statistic) -> dict:
    d = {
        "evidence_id": s.evidence_id,
        "key": s.key,
        "value": s.value,
        "ticket_count": s.ticket_count,
        "low_sample": s.low_sample,
        "missing_field": s.missing_field,
    }
    if isinstance(s, ClaimStatistic):
        d["claim_text"] = s.claim_text
        d["source_interview"] = s.source_interview
    return d


def build_findings(tickets: list[dict], source_name: str) -> dict:
    claims = test_interview_claims(tickets)
    stats = compute_distributions(tickets) + compute_outcome_shares(tickets) + compute_history_baseline(tickets)
    all_stats = assign_evidence_ids(stats + claims)
    return {
        "generated_from": source_name,
        "claims_version": CLAIMS_VERSION,
        "ticket_total": len(tickets),
        "statistics": [_stat_dict(s) for s in all_stats if not isinstance(s, ClaimStatistic)],
        "interview_claims": [_stat_dict(s) for s in all_stats if isinstance(s, ClaimStatistic)],
    }


def _fmt(v: object) -> str:
    if isinstance(v, (dict, list)):
        return "`" + json.dumps(v, sort_keys=True) + "`"
    return str(v)


def render_markdown(findings: dict) -> str:
    lines = [
        "# Discovery findings",
        "",
        f"Generated from `{findings['generated_from']}` ({findings['ticket_total']} tickets). "
        "Measured values only; no claim verdicts are stated.",
        "",
        "## Interview claims (measured)",
        "",
        "| Evidence_ID | Source interview | Claim | Measured value | Tickets | Low sample | Missing field |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in findings["interview_claims"]:
        lines.append(
            f"| {c['evidence_id']} | {c['source_interview']} | {c['claim_text']} | {_fmt(c['value'])} | "
            f"{_fmt(c['ticket_count'])} | {'yes' if c['low_sample'] else 'no'} | {_fmt(c['missing_field'])} |"
        )
    groups: dict[str, list[dict]] = {}
    for s in findings["statistics"]:
        groups.setdefault(s["key"].split(".")[0], []).append(s)
    for name in sorted(groups):
        lines += ["", f"## {name}", "", "| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |", "|---|---|---|---|---|---|"]
        for s in groups[name]:
            lines.append(
                f"| {s['evidence_id']} | {s['key']} | {_fmt(s['value'])} | {_fmt(s['ticket_count'])} | "
                f"{'yes' if s['low_sample'] else 'no'} | {_fmt(s['missing_field'])} |"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evaluation.discovery_analysis")
    parser.add_argument("--input", default="05_Datasets/development_tickets.json")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)

    if is_forbidden_input(args.input):
        print(f"error: refusing {Path(args.input).name}: {REFUSAL_MESSAGE}.", file=sys.stderr)
        return 2
    try:
        with open(args.input, encoding="utf-8") as fh:
            tickets = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read input: {exc}", file=sys.stderr)
        return 1
    if not isinstance(tickets, list):
        print("error: input must be a JSON list of tickets", file=sys.stderr)
        return 1
    tickets = [t for t in tickets if isinstance(t, dict)]

    findings = build_findings(tickets, Path(args.input).name)
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "findings.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(findings, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    with open(out_dir / "findings.md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_markdown(findings))
    print(f"wrote {out_dir / 'findings.json'} and {out_dir / 'findings.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
