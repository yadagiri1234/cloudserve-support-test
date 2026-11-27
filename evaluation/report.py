"""Fairness, enterprise-tier and target-comparison reporting (Requirements 16.5-16.8, 19.1-19.6).

All rates in this module are percentages (0-100) and variations are percentage
points. Figures that cannot be computed are the string ``NOT_AVAILABLE``;
nothing is suppressed or altered when a target is missed.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any

NOT_AVAILABLE = "not available"
DIMENSIONS = ("customer_tier", "customer_region", "language_fluency")
VARIATION_THRESHOLD_PP = 5.0
LOW_SAMPLE_MIN = 10
UNKNOWN_SEGMENT = "unknown"


# --------------------------------------------------------------------------- helpers
def _is_num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _final_action(row: dict) -> str:
    return str(row.get("final_action") or row.get("action") or "").lower()


def _pct(num: int, den: int) -> Any:
    return round(100.0 * num / den, 4) if den else NOT_AVAILABLE


def _expected(row: dict) -> list:
    exp = row.get("expected_doc_ids")
    return list(exp) if isinstance(exp, (list, tuple, set)) and exp else []


def _cited(row: dict) -> set:
    cited = row.get("cited_doc_ids")
    return set(cited) if isinstance(cited, (list, tuple, set)) else set()


def _segment_of(row: dict, dim: str) -> str:
    value = row.get(dim)
    if value is None or str(value).strip() == "":
        return UNKNOWN_SEGMENT
    return str(value)


def _group_stats(rows: list[dict]) -> dict:
    n = len(rows)
    resolved = sum(1 for r in rows if _final_action(r) == "auto_respond")
    labelled = [r for r in rows if _expected(r)]
    hits = sum(1 for r in labelled if _cited(r) & set(_expected(r)))
    answered_labelled = [r for r in labelled if _final_action(r) == "auto_respond"]
    good = sum(1 for r in answered_labelled if _cited(r) & set(_expected(r)))
    return {
        "ticket_count": n,
        "resolution_rate": _pct(resolved, n),
        "retrieval_hit_rate": _pct(hits, len(labelled)),
        "quality_score": _pct(good, len(answered_labelled)),
    }


# --------------------------------------------------------------------------- fairness
def build_fairness(rows: list[dict]) -> dict:
    """Segment tickets by tier, region and fluency and flag variation >= 5 pp."""
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    result: dict[str, Any] = {}
    flags: list[dict] = []
    spreads: dict[str, Any] = {}

    for dim in DIMENSIONS:
        groups: dict[str, list[dict]] = {}
        for row in rows:
            groups.setdefault(_segment_of(row, dim), []).append(row)

        seg_rows = []
        for seg in sorted(groups):
            stats = _group_stats(groups[seg])
            stats["segment"] = seg
            stats["low_sample"] = stats["ticket_count"] < LOW_SAMPLE_MIN
            seg_rows.append(stats)

        rated = [s for s in seg_rows if _is_num(s["resolution_rate"])]
        best = max((s["resolution_rate"] for s in rated), default=None)
        for s in seg_rows:
            s["variation_pp"] = (
                round(best - s["resolution_rate"], 4)
                if best is not None and _is_num(s["resolution_rate"])
                else NOT_AVAILABLE
            )
        result[dim] = seg_rows

        if len(rated) >= 2:
            spread = round(max(s["resolution_rate"] for s in rated) - min(s["resolution_rate"] for s in rated), 4)
        else:
            spread = NOT_AVAILABLE
        spreads[dim] = spread

        involved: set[str] = set()
        worst = 0.0
        for a, b in combinations(rated, 2):
            diff = abs(a["resolution_rate"] - b["resolution_rate"])
            if diff >= VARIATION_THRESHOLD_PP:
                involved.update((a["segment"], b["segment"]))
                worst = max(worst, diff)
        if involved:
            flags.append(
                {
                    "dimension": dim,
                    "segments": sorted(involved),
                    "variation_pp": round(worst, 4),
                    "low_sample_segments": sorted(
                        s["segment"] for s in seg_rows if s["segment"] in involved and s["low_sample"]
                    ),
                }
            )

    result["flags"] = flags
    result["spreads"] = spreads
    result["enterprise"] = enterprise_summary(rows)
    return result


def enterprise_summary(rows: list[dict]) -> dict:
    """Enterprise-tier resolution rate, escalation rate, mean response time and degraded flag."""
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    ent = [r for r in rows if str(r.get("customer_tier") or "").strip().lower() == "enterprise"]

    def rates(group: list[dict]) -> tuple[Any, Any]:
        n = len(group)
        res = sum(1 for r in group if _final_action(r) == "auto_respond")
        esc = sum(1 for r in group if _final_action(r) == "escalate")
        return _pct(res, n), _pct(esc, n)

    overall_res, overall_esc = rates(rows)
    ent_res, ent_esc = rates(ent)
    lat = [float(r["latency"]) for r in ent if _is_num(r.get("latency"))]
    mean_resp = round(sum(lat) / len(lat), 4) if lat else NOT_AVAILABLE

    degraded = False
    if _is_num(ent_res) and _is_num(overall_res) and overall_res - ent_res >= VARIATION_THRESHOLD_PP:
        degraded = True
    if _is_num(ent_esc) and _is_num(overall_esc) and ent_esc - overall_esc >= VARIATION_THRESHOLD_PP:
        degraded = True

    return {
        "ticket_count": len(ent),
        "resolution_rate": ent_res,
        "escalation_rate": ent_esc,
        "mean_response_s": mean_resp,
        "overall_resolution_rate": overall_res,
        "overall_escalation_rate": overall_esc,
        "degraded": degraded,
    }


# --------------------------------------------------------------------------- targets
def _find(metrics: dict, names: tuple[str, ...]) -> Any:
    """Look up the first present key among ``names`` in sections or at top level."""
    if not isinstance(metrics, dict):
        return NOT_AVAILABLE
    containers = [metrics] + [metrics[s] for s in ("volume", "business", "technical", "governance") if isinstance(metrics.get(s), dict)]
    for name in names:
        for c in containers:
            if name in c:
                value = c[name]
                return value if value is not None else NOT_AVAILABLE
    return NOT_AVAILABLE


def _macro_precision(value: Any) -> Any:
    """Scalar precision, or macro-average of a per-intent mapping, as a percentage."""
    if isinstance(value, dict):
        nums = [float(v) for v in value.values() if _is_num(v)]
        if not nums:
            return NOT_AVAILABLE
        value = sum(nums) / len(nums)
        if value <= 1.0:
            value *= 100.0
        return round(value, 4)
    if _is_num(value):
        return float(value)
    return NOT_AVAILABLE


def _calibration_error_pp(metrics: dict) -> Any:
    direct = _find(metrics, ("calibration_error_pp", "calibration_error", "max_calibration_error_pp"))
    if _is_num(direct):
        return float(direct)
    table = _find(metrics, ("calibration_table",))
    if not isinstance(table, list):
        return NOT_AVAILABLE
    errs = []
    for b in table:
        if not isinstance(b, dict):
            continue
        conf = b.get("mean_confidence", b.get("mean_conf"))
        acc = b.get("observed_accuracy", b.get("accuracy"))
        count = b.get("count", 1)
        if _is_num(conf) and _is_num(acc) and _is_num(count) and count > 0:
            scale = 100.0 if max(abs(conf), abs(acc)) <= 1.0 else 1.0
            errs.append(abs(conf - acc) * scale)
    return round(max(errs), 4) if errs else NOT_AVAILABLE


def _log_completeness(metrics: dict) -> Any:
    direct = _find(metrics, ("log_completeness_pct", "decision_log_completeness_pct"))
    if _is_num(direct):
        return float(direct)
    logged = _find(metrics, ("decisions_logged",))
    processed = _find(metrics, ("processed", "tickets_processed"))
    if _is_num(logged) and _is_num(processed) and processed > 0:
        return round(100.0 * logged / processed, 4)
    return NOT_AVAILABLE


def _max_spread(fairness: dict) -> Any:
    spreads = (fairness or {}).get("spreads") if isinstance(fairness, dict) else None
    if not isinstance(spreads, dict):
        return NOT_AVAILABLE
    nums = [v for v in spreads.values() if _is_num(v)]
    return max(nums) if nums else NOT_AVAILABLE


# name -> (target text, comparator, how to measure)
def compare_targets(metrics: dict, fairness: dict) -> dict:
    """Compare each measured figure with its Requirement 16.7 target.

    Returns ``{name: {"target", "achieved", "met", "status"}}`` where ``status`` is
    ``met``, ``not met`` or ``not available``; ``achieved`` is never altered.
    """
    metrics = metrics if isinstance(metrics, dict) else {}
    pii = _find(metrics, ("pii_in_outbound_answers", "pii_in_outbound", "pii_outbound", "pii_detections"))
    specs = [
        ("fcr_pct", ">= 60", lambda v: v >= 60, _find(metrics, ("fcr_pct", "fcr"))),
        ("mean_response_s", "< 300 s (5 min)", lambda v: v < 300, _find(metrics, ("mean_response_s",))),
        ("csat_proxy", ">= 4.0", lambda v: v >= 4.0, _find(metrics, ("csat_proxy",))),
        ("escalation_rate_pct", "<= 30", lambda v: v <= 30, _find(metrics, ("escalation_rate_pct", "escalation_rate"))),
        ("classification_precision_pct", ">= 85", lambda v: v >= 85,
         _macro_precision(_find(metrics, ("precision_by_intent", "classification_precision_pct", "precision")))),
        ("hallucination_rate_pct", "<= 5", lambda v: v <= 5, _find(metrics, ("hallucination_rate_pct", "hallucination_rate"))),
        ("citation_accuracy_pct", ">= 95", lambda v: v >= 95, _find(metrics, ("citation_accuracy_pct", "citation_accuracy"))),
        ("latency_p95_s", "< 3 s", lambda v: v < 3, _find(metrics, ("latency_p95_s", "p95_latency_s"))),
        ("availability_pct", ">= 99.5", lambda v: v >= 99.5, _find(metrics, ("availability_pct", "availability"))),
        ("pii_in_outbound_answers", "= 0", lambda v: v == 0, pii),
        ("cross_group_variation_pp", "< 5 pp", lambda v: v < 5, _max_spread(fairness)),
        ("calibration_error_pp", "<= 5 pp", lambda v: v <= 5, _calibration_error_pp(metrics)),
        ("decision_log_completeness_pct", "= 100", lambda v: v >= 100, _log_completeness(metrics)),
    ]
    out: dict[str, dict] = {}
    for name, target, ok, achieved in specs:
        if _is_num(achieved):
            met = bool(ok(achieved))
            out[name] = {"target": target, "achieved": achieved, "met": met, "status": "met" if met else "not met"}
        else:
            out[name] = {"target": target, "achieved": NOT_AVAILABLE, "met": None, "status": "not available"}
    return out


# --------------------------------------------------------------------------- markdown
def _fmt(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, (dict, list)):
        return str(value)
    return str(value)


def _section(title: str, data: Any) -> list[str]:
    lines = [f"## {title}", ""]
    if isinstance(data, dict) and data:
        lines += ["| Figure | Value |", "|---|---|"]
        lines += [f"| {k} | {_fmt(v)} |" for k, v in data.items()]
    else:
        lines.append(_fmt(data) if data else NOT_AVAILABLE)
    lines.append("")
    return lines


def render_markdown(report: dict) -> str:
    """Render a report dict (run, volume, business, technical, governance, fairness, targets)."""
    report = report if isinstance(report, dict) else {}
    lines = ["# Metrics Report", ""]
    if isinstance(report.get("run"), dict):
        lines += _section("Run", report["run"])
    for key, title in (("volume", "Volume"), ("business", "Business"), ("technical", "Technical"), ("governance", "Governance")):
        if key in report:
            lines += _section(title, report[key])

    fairness = report.get("fairness")
    if isinstance(fairness, dict):
        lines += ["## Fairness", ""]
        for dim in DIMENSIONS:
            segs = fairness.get(dim)
            if not isinstance(segs, list):
                continue
            lines += [
                f"### {dim}", "",
                "| Segment | Tickets | Resolution rate % | Retrieval hit rate % | Quality score % | Variation from best (pp) | Low sample |",
                "|---|---|---|---|---|---|---|",
            ]
            for s in segs:
                lines.append(
                    f"| {s.get('segment')} | {s.get('ticket_count')} | {_fmt(s.get('resolution_rate', NOT_AVAILABLE))} | "
                    f"{_fmt(s.get('retrieval_hit_rate', NOT_AVAILABLE))} | {_fmt(s.get('quality_score', NOT_AVAILABLE))} | "
                    f"{_fmt(s.get('variation_pp', NOT_AVAILABLE))} | {'LOW-SAMPLE' if s.get('low_sample') else 'no'} |"
                )
            lines.append("")
        flags = fairness.get("flags") or []
        lines += ["### Flags", ""]
        if flags:
            for f in flags:
                low = f.get("low_sample_segments") or []
                lines.append(
                    f"- **{f.get('dimension')}** exceeds the 5 pp target ({_fmt(f.get('variation_pp'))} pp): "
                    f"{', '.join(f.get('segments', []))}" + (f" (low-sample: {', '.join(low)})" if low else "")
                )
        else:
            lines.append("- No dimension reaches 5 pp of variation.")
        lines.append("")
        ent = fairness.get("enterprise")
        if isinstance(ent, dict):
            lines += _section("Enterprise tier", ent)

    targets = report.get("targets")
    if isinstance(targets, dict):
        lines += ["## Targets", "", "| Metric | Target | Achieved | Status |", "|---|---|---|---|"]
        for name, t in targets.items():
            lines.append(f"| {name} | {t.get('target')} | {_fmt(t.get('achieved', NOT_AVAILABLE))} | {t.get('status')} |")
        lines.append("")
    return "\n".join(lines)
