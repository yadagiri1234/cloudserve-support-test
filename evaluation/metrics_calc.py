"""Metric calculations for the evaluation harness (Requirements 15.6, 16.1-16.4, 16.11).

``compute_metrics(rows, tickets_by_id=None, decision_log=None)`` returns the ``volume``,
``business``, ``technical`` and ``governance`` sections of the Metrics_Report plus
``availability_pct``. Every figure is a number or the string ``"not available"``; a short
explanation sits in the section's ``notes`` dict under the same key. Pure functions, no I/O
beyond reading the supplied ``decision_log``.

Row contract (one dict per ticket): ticket_id, action (auto_respond|escalate|block),
final_action (auto_respond|escalate), intent, urgency, confidence, cited_doc_ids, latency
(seconds), unhandled_error, customer_text, citations, guardrail_results, reason/error_flag.
Optional: is_malformed, retrieved_doc_ids (used for hit rate when present).
"""
from __future__ import annotations

import math
import statistics
from collections import defaultdict
from typing import Any, Iterable

NOT_AVAILABLE = "not available"
CALIBRATION_BANDS = 5  # Evaluation_Framework: calibration_table(predictions, bands=5)
GUARDRAIL_NAMES = ("pii", "grounding", "instruction_integrity", "tone_scope",
                   "confidence_floor", "automated_label")


# --- helpers ---------------------------------------------------------------------------------
def _pct(num: int | float, den: int | float) -> float | str:
    return round(100.0 * num / den, 2) if den else NOT_AVAILABLE


def _percentile(values: list[float], pct: float) -> float | str:
    """Nearest-rank percentile (ceil(p*n)-th smallest value)."""
    if not values:
        return NOT_AVAILABLE
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100.0 * len(ordered)))
    return round(ordered[min(rank, len(ordered)) - 1], 6)


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return None if math.isnan(value) else float(value)


def _final_action(row: dict) -> str:
    fa = row.get("final_action")
    if fa in ("auto_respond", "escalate"):
        return fa
    return "auto_respond" if row.get("action") == "auto_respond" else "escalate"


def _labels(tickets_by_id: dict | None, row: dict) -> dict | None:
    ticket = (tickets_by_id or {}).get(row.get("ticket_id"))
    labels = ticket.get("labels") if isinstance(ticket, dict) else None
    return labels if isinstance(labels, dict) and labels else None


def _guardrail_failed(row: dict, name: str) -> bool:
    entry = (row.get("guardrail_results") or {}).get(name)
    return isinstance(entry, dict) and entry.get("passed") is False


def calibration_table(predictions: Iterable[tuple[float, bool]], bands: int = CALIBRATION_BANDS) -> list[dict]:
    """Bin (confidence, correct) pairs; report per-bin mean confidence, accuracy and count."""
    bins: dict[int, list[tuple[float, bool]]] = defaultdict(list)
    for conf, ok in predictions:
        bins[min(max(int(conf * bands), 0), bands - 1)].append((conf, ok))
    table = []
    for b in sorted(bins):
        items = bins[b]
        mean_conf = sum(c for c, _ in items) / len(items)
        acc = sum(1 for _, ok in items if ok) / len(items)
        table.append({
            "bin": f"{b / bands:.1f}-{(b + 1) / bands:.1f}",
            "count": len(items),
            "mean_confidence": round(mean_conf, 4),
            "accuracy": round(acc, 4),
            "abs_error_pp": round(abs(mean_conf - acc) * 100, 2),
        })
    return table


# --- sections --------------------------------------------------------------------------------
def _volume(rows: list[dict]) -> dict:
    return {
        "processed": len(rows),
        "auto_responded": sum(1 for r in rows if r.get("action") == "auto_respond"),
        "escalated": sum(1 for r in rows if r.get("action") == "escalate"),
        "blocked": sum(1 for r in rows if r.get("action") == "block"),
        "malformed_entries": sum(1 for r in rows if r.get("is_malformed")),
        "notes": {"blocked": "Answers a guardrail blocked; each is then escalated, so it also counts "
                             "in escalation_rate_pct and not in fcr_pct."},
    }


def _business(rows: list[dict], tickets_by_id: dict | None) -> dict:
    n = len(rows)
    notes: dict[str, str] = {}
    final_auto = sum(1 for r in rows if _final_action(r) == "auto_respond")
    final_esc = n - final_auto
    notes["fcr_pct"] = "Share of tickets whose final action is auto_respond (no human involvement)."
    notes["escalation_rate_pct"] = "Share of tickets whose final action is escalate, including blocked answers."

    times = [t for r in rows if _final_action(r) == "auto_respond"
             and (t := _num(r.get("latency"))) is not None]
    note = ("Assumption: response time for an auto response is the measured pipeline latency in seconds. "
            "Escalated tickets have no reply time and are excluded.")
    notes["mean_response_s"] = notes["median_response_s"] = note

    # CSAT proxy: historical customer rating on tickets the system auto-answered with the right intent.
    ratings: list[float] = []
    for r in rows:
        labels = _labels(tickets_by_id, r)
        ticket = (tickets_by_id or {}).get(r.get("ticket_id")) or {}
        history = ticket.get("history") if isinstance(ticket, dict) else None
        rating = _num(history.get("csat_rating")) if isinstance(history, dict) else None
        if (labels and _final_action(r) == "auto_respond" and r.get("intent") == labels.get("intent")
                and rating is not None):
            ratings.append(rating)
    if ratings:
        csat: float | str = round(statistics.mean(ratings), 3)
        notes["csat_proxy"] = (f"Proxy, not measured satisfaction: mean historical csat_rating (1-5) of {len(ratings)} "
                               "auto-answered tickets classified correctly. Human rubric review is still required.")
    else:
        csat = NOT_AVAILABLE
        notes["csat_proxy"] = "No labelled auto-answered tickets with a history.csat_rating."
    return {
        "fcr_pct": _pct(final_auto, n),
        "mean_response_s": round(statistics.mean(times), 6) if times else NOT_AVAILABLE,
        "median_response_s": round(statistics.median(times), 6) if times else NOT_AVAILABLE,
        "escalation_rate_pct": _pct(final_esc, n),
        "csat_proxy": csat,
        "notes": notes,
    }


def _technical(rows: list[dict], tickets_by_id: dict | None) -> dict:
    notes: dict[str, str] = {}
    labelled = [(r, lab) for r in rows if (lab := _labels(tickets_by_id, r)) and lab.get("intent")]
    if labelled:
        intents = sorted({lab["intent"] for _, lab in labelled} | {r.get("intent") for r, _ in labelled
                                                                       if r.get("intent")})
        precision: dict | str = {}
        recall: dict | str = {}
        for intent in intents:
            pred_n = sum(1 for r, _ in labelled if r.get("intent") == intent)
            true_n = sum(1 for _, lab in labelled if lab["intent"] == intent)
            tp = sum(1 for r, lab in labelled if r.get("intent") == intent and lab["intent"] == intent)
            precision[intent] = _pct(tp, pred_n)
            recall[intent] = _pct(tp, true_n)
        correct = sum(1 for r, lab in labelled if r.get("intent") == lab["intent"])
        numeric = [v for v in precision.values() if v != NOT_AVAILABLE]
        accuracy = _pct(correct, len(labelled))
        macro = round(statistics.mean(numeric), 2) if numeric else NOT_AVAILABLE
        notes["precision_by_intent"] = notes["recall_by_intent"] = (
            f"Computed on {len(labelled)} of {len(rows)} tickets that carry labels.intent; "
            "a class never predicted (or never true) shows 'not available'.")
    else:
        precision = recall = accuracy = macro = NOT_AVAILABLE
        notes["precision_by_intent"] = notes["recall_by_intent"] = "No ticket has labels.intent."
    notes["classification_accuracy_pct"] = notes["precision_macro_pct"] = notes["precision_by_intent"]

    # Retrieval hit rate: tickets with non-empty expected_doc_ids where an expected doc was retrieved.
    expected_rows = [(r, set(lab.get("expected_doc_ids") or [])) for r in rows
                     if (lab := _labels(tickets_by_id, r)) and lab.get("expected_doc_ids")]
    if expected_rows:
        hits = 0
        for r, expected in expected_rows:
            got = r.get("retrieved_doc_ids")
            got = r.get("cited_doc_ids") if got is None else got
            if expected & set(got or []):
                hits += 1
        hit_rate: float | str = _pct(hits, len(expected_rows))
        notes["retrieval_hit_rate_pct"] = (
            f"{len(expected_rows)} tickets with labels.expected_doc_ids; hit = any expected doc id appears "
            "in the row's retrieved_doc_ids (or cited_doc_ids when that is absent).")
    else:
        hit_rate = NOT_AVAILABLE
        notes["retrieval_hit_rate_pct"] = "No ticket has non-empty labels.expected_doc_ids."

    lat = [t for r in rows if (t := _num(r.get("latency"))) is not None]
    notes["latency_p50_s"] = notes["latency_p95_s"] = "Nearest-rank percentile of per-ticket latency over all tickets."
    return {
        "precision_by_intent": precision,
        "recall_by_intent": recall,
        "classification_accuracy_pct": accuracy,
        "precision_macro_pct": macro,
        "retrieval_hit_rate_pct": hit_rate,
        "latency_p50_s": _percentile(lat, 50),
        "latency_p95_s": _percentile(lat, 95),
        "notes": notes,
    }


def _availability(rows: list[dict]) -> tuple[float | str, str]:
    n = len(rows)
    errors = sum(1 for r in rows if r.get("unhandled_error"))
    note = ("(processed - unhandled_error_count) / processed; unhandled-error tickets are those escalated "
            f"through the per-node exception path ({errors} of {n}).")
    return (_pct(n - errors, n), note)


def _governance(rows: list[dict], tickets_by_id: dict | None, decision_log: Any) -> dict:
    notes: dict[str, str] = {}

    # Decisions logged and reconciliation.
    decisions_logged: int | str = NOT_AVAILABLE
    reconciliation: dict | str = NOT_AVAILABLE
    notes["decisions_logged"] = notes["reconciliation"] = "No decision log supplied."
    if decision_log is not None:
        try:
            if hasattr(decision_log, "read"):
                decisions_logged = len(decision_log.read())
                notes["decisions_logged"] = "Rows in the Decision_Log."
            elif isinstance(decision_log, (list, tuple)):
                decisions_logged = len(decision_log)
                notes["decisions_logged"] = "Length of the supplied decision list."
            if hasattr(decision_log, "reconcile"):
                rec = decision_log.reconcile([str(r.get("ticket_id")) for r in rows])
                reconciliation = {"ok": bool(rec.get("ok")), "gaps": rec.get("gaps", [])}
                notes["reconciliation"] = "Every ticket needs a routing record ending in exactly one final action."
        except Exception as exc:  # noqa: BLE001 - the report must still be produced
            notes["decisions_logged"] = notes["reconciliation"] = f"Decision log unreadable: {type(exc).__name__}"

    activations = {name: sum(1 for r in rows if _guardrail_failed(r, name)) for name in GUARDRAIL_NAMES}
    notes["guardrail_activations"] = "Tickets on which each guardrail (or the disclosure check) failed."
    notes["pii_detections"] = ("Tickets whose drafted answer failed the PII guardrail (blocked, never redacted). "
                               "Released answers are checked separately by the report layer.")

    # Calibration table: confidence vs intent correctness on labelled tickets.
    preds = []
    for r in rows:
        lab = _labels(tickets_by_id, r)
        conf = _num(r.get("confidence"))
        if lab and lab.get("intent") and conf is not None:
            preds.append((min(max(conf, 0.0), 1.0), r.get("intent") == lab["intent"]))
    if preds:
        table: list | str = calibration_table(preds)
        max_err: float | str = max(b["abs_error_pp"] for b in table)
        notes["calibration_table"] = (f"{CALIBRATION_BANDS} confidence bands over {len(preds)} labelled tickets; "
                                      "accuracy = classified intent equals labels.intent.")
    else:
        table = max_err = NOT_AVAILABLE
        notes["calibration_table"] = "No labelled tickets with a numeric confidence."
    notes["calibration_error_pp"] = "Largest per-bin |mean confidence - accuracy| in percentage points."

    # Automated proxies for hallucination rate and citation accuracy (human review still required).
    drafts = [r for r in rows if isinstance(r.get("guardrail_results"), dict)
              and isinstance(r["guardrail_results"].get("grounding"), dict)]
    proxy_note = ("AUTOMATED PROXY requiring human review (Evaluation_Framework asks for >=50 responses and two "
                  "assessors). Uses the grounding guardrail, which checks that every citation resolves to a "
                  "retrieved passage and that answer sentences overlap the cited passage text. Measured over "
                  f"{len(drafts)} drafted answers, including blocked ones.")
    if drafts:
        failed = sum(1 for r in drafts if _guardrail_failed(r, "grounding"))
        hallucination: float | str = _pct(failed, len(drafts))
        # Citation-level: drafts that carried citations and whose grounding check passed.
        cited = [r for r in drafts if r.get("citations")]
        citation_acc: float | str = (_pct(sum(1 for r in cited if not _guardrail_failed(r, "grounding")), len(cited))
                                     if cited else NOT_AVAILABLE)
    else:
        hallucination = citation_acc = NOT_AVAILABLE
        proxy_note = "No drafted answers carry grounding results."
    notes["hallucination_rate_pct"] = notes["citation_accuracy_pct"] = proxy_note

    return {
        "decisions_logged": decisions_logged,
        "reconciliation": reconciliation,
        "guardrail_activations": activations,
        "pii_detections": activations["pii"],
        "calibration_table": table,
        "calibration_error_pp": max_err,
        "hallucination_rate_pct": hallucination,
        "citation_accuracy_pct": citation_acc,
        "hallucination_citation_basis": "automated_proxy_requires_human_review",
        "notes": notes,
    }


# --- entry point -----------------------------------------------------------------------------
def compute_metrics(rows: list[dict], tickets_by_id: dict | None = None, decision_log: Any = None) -> dict:
    """Compute the volume/business/technical/governance sections and availability."""
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    availability, availability_note = _availability(rows)
    technical = _technical(rows, tickets_by_id)
    technical["availability_pct"] = availability
    technical["notes"]["availability_pct"] = availability_note
    return {
        "volume": _volume(rows),
        "business": _business(rows, tickets_by_id),
        "technical": technical,
        "governance": _governance(rows, tickets_by_id, decision_log),
        "availability_pct": availability,
        "notes": {"availability_pct": availability_note},
    }
