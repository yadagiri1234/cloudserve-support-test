"""Derive the routing configuration from development-set analysis (Requirements 3.4, 3.6, 5.8, 15.10).

Reads ``data/development_tickets.json`` ONLY (never the validation set), runs the offline
classifier, and writes ``config/routing_config.json`` with the confidence threshold, the
Must_Not_Auto_Respond_Class list, calibration parameters and every supporting count.

Run: ``python -m evaluation.calibrate``
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.calibration import apply_calibration_params  # noqa: E402
from src.classify import classify_offline  # noqa: E402

DEV_PATH = REPO_ROOT / "data" / "development_tickets.json"  # the only dataset read here
OUTPUT_PATH = REPO_ROOT / "config" / "routing_config.json"
N_FOLDS = 5
N_BINS = 10
MIN_BLOCK = 80  # minimum samples per calibration step (80 gives <=5pp cross-validated bin error; 100 and 125 do not)
MAX_BIN_ERROR_PP = 5.0
THRESHOLD_FLOOR = 0.80  # never derive a threshold below the documented default
COST_WRONG_AUTO = 5.0  # a wrong auto-answer reaches a customer
COST_ESCALATION = 1.0  # an unnecessary escalation costs one human review


def isotonic_fit(pairs: list[tuple[float, int]]) -> dict:
    """Laplace-smoothed isotonic regression (pool adjacent violators), piecewise constant."""
    pairs = sorted(pairs)
    blocks: list[list[float]] = []  # [sum_correct, count, first_x]
    for x, y in pairs:
        blocks.append([float(y), 1.0, x])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s, n, _ = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += n
    # Pool into blocks of at least MIN_BLOCK samples so Laplace smoothing is not applied to
    # singletons, then restore monotonicity.
    merged: list[list[float]] = []
    cur: list[float] | None = None
    for b in blocks:
        if cur is None:
            cur = list(b)
        else:
            cur[0] += b[0]
            cur[1] += b[1]
        if cur[1] >= MIN_BLOCK:
            merged.append(cur)
            cur = None
    if cur is not None:
        if merged:
            merged[-1][0] += cur[0]
            merged[-1][1] += cur[1]
        else:
            merged.append(cur)
    blocks = []
    for b in merged:
        blocks.append(b)
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s, n, _ = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += n
    return {
        "method": "isotonic_laplace",
        "thresholds": [round(b[2], 6) for b in blocks],
        "values": [round((b[0] + 1.0) / (b[1] + 2.0), 6) for b in blocks],
    }


def calibration_table(preds: list[tuple[float, int]]) -> list[dict]:
    bins = defaultdict(list)
    for conf, ok in preds:
        bins[min(int(conf * N_BINS), N_BINS - 1)].append((conf, ok))
    table = []
    for b in sorted(bins):
        items = bins[b]
        mean_conf = sum(c for c, _ in items) / len(items)
        acc = sum(o for _, o in items) / len(items)
        table.append({
            "bin": f"{b / N_BINS:.1f}-{(b + 1) / N_BINS:.1f}",
            "count": len(items),
            "mean_confidence": round(mean_conf, 4),
            "accuracy": round(acc, 4),
            "abs_error_pp": round(abs(mean_conf - acc) * 100, 2),
        })
    return table


def _oof_predictions(tickets: list[dict]) -> tuple[list[dict], str]:
    """Out-of-fold offline predictions: tables are rebuilt from each training fold only.

    Folds are grouped by ticket body because the development set repeats bodies with different
    subjects; plain k-fold would leak identical text into the held-out fold and report ~100%.
    """
    import numpy as np
    from sklearn.model_selection import StratifiedGroupKFold

    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_classifier_tables as builder
    from src import classify as cl

    texts = [cl._ticket_text(SimpleNamespace(subject=t.get("subject", ""), body=t.get("body", ""))) for t in tickets]
    intents = [t["labels"]["intent"] for t in tickets]
    seen: dict[str, int] = {}
    groups = [seen.setdefault(t.get("body", ""), len(seen)) for t in tickets]
    embeddings = None
    use_emb = cl._embedder() is not None
    if use_emb:
        embeddings = cl._embedder().encode(texts, normalize_embeddings=True)
    real_loader = cl.load_tables
    out: list[dict | None] = [None] * len(tickets)
    try:
        splitter = StratifiedGroupKFold(N_FOLDS, shuffle=True, random_state=0)
        for train, test in splitter.split(texts, intents, groups):
            fold = builder.build_tables(
                [tickets[i] for i in train], use_emb, None if embeddings is None else embeddings[train]
            )
            cl.load_tables = lambda fold=fold: fold  # score_intents/score_urgency read this
            for i in test:
                c = cl.classify_offline(SimpleNamespace(subject=tickets[i].get("subject", ""), body=tickets[i].get("body", "")))
                out[i] = {"pred": c.intent, "urgency": c.urgency, "raw": c.confidence,
                          "margin": round(c.confidence - (c.alternatives[0][1] if c.alternatives else 0.0), 6)}
    finally:
        cl.load_tables = real_loader
    return [o for o in out if o is not None], ("keyword+embedding" if use_emb else "keyword")


def main() -> dict:
    tickets = json.loads(DEV_PATH.read_text(encoding="utf-8"))
    oof_pred, backend = _oof_predictions(tickets)
    insample = [classify_offline(SimpleNamespace(subject=t.get("subject", ""), body=t.get("body", ""))) for t in tickets]
    rows = []
    for t, o in zip(tickets, oof_pred):
        lab = t["labels"]
        rows.append({
            "raw": o["raw"],
            "ok": int(o["pred"] == lab["intent"]),
            "pred": o["pred"],
            "true": lab["intent"],
            "urg_ok": int(o["urgency"] == lab["urgency"]),
            "margin": o["margin"],
            "mnar": bool(lab["must_not_auto_respond"]),
            "route": lab["expected_route"],
        })
    insample_acc = sum(c.intent == t["labels"]["intent"] for c, t in zip(insample, tickets)) / len(tickets)
    urgency_counts = Counter(t["labels"]["urgency"] for t in tickets)
    urgency_report = {
        "held_out_accuracy": round(sum(r["urg_ok"] for r in rows) / len(rows), 4),
        "majority_class_accuracy": round(max(urgency_counts.values()) / len(tickets), 4),
        "in_sample_accuracy": round(sum(c.urgency == t["labels"]["urgency"] for c, t in zip(insample, tickets)) / len(tickets), 4),
    }
    # Must_Not_Auto_Respond classes, from labels (intent is in the class when flagged tickets exist).
    per_intent = defaultdict(Counter)
    for r in rows:
        per_intent[r["true"]]["total"] += 1
        per_intent[r["true"]]["flagged"] += r["mnar"]
    mnar_classes = sorted(i for i, c in per_intent.items() if c["flagged"] > 0)
    mixed = sorted(i for i in mnar_classes if per_intent[i]["flagged"] != per_intent[i]["total"])
    mnar_counts = {i: {"flagged": per_intent[i]["flagged"], "total": per_intent[i]["total"]} for i in mnar_classes}
    flagged_total = sum(r["mnar"] for r in rows)

    # Per-intent precision (predicted-intent view) and recall.
    precision = {}
    for intent in sorted({r["pred"] for r in rows} | {r["true"] for r in rows}):
        pred_n = sum(r["pred"] == intent for r in rows)
        tp = sum(r["pred"] == intent and r["true"] == intent for r in rows)
        true_n = sum(r["true"] == intent for r in rows)
        precision[intent] = {
            "predicted": pred_n, "true_positive": tp, "support": true_n,
            "precision": round(tp / pred_n, 4) if pred_n else None,
            "recall": round(tp / true_n, 4) if true_n else None,
            "auto_respond_eligible": intent not in mnar_classes,
        }

    # Calibration: out-of-fold predictions from a calibrator fitted on the other folds.
    order = sorted(range(len(rows)), key=lambda i: tickets[i]["ticket_id"])
    folds = [order[k::N_FOLDS] for k in range(N_FOLDS)]
    oof = [0.0] * len(rows)
    for k in range(N_FOLDS):
        held = set(folds[k])
        params = isotonic_fit([(rows[i]["raw"], rows[i]["ok"]) for i in range(len(rows)) if i not in held])
        for i in held:
            oof[i] = apply_calibration_params(rows[i]["raw"], params)
    final = isotonic_fit([(r["raw"], r["ok"]) for r in rows])
    cv_table = calibration_table([(oof[i], rows[i]["ok"]) for i in range(len(rows))])
    raw_table = calibration_table([(r["raw"], r["ok"]) for r in rows])
    cv_max_err = max(b["abs_error_pp"] for b in cv_table)
    raw_max_err = max(b["abs_error_pp"] for b in raw_table)

    # Threshold: scan calibrated (out-of-fold) confidence; router only escalates on
    # must-not class, confidence, and empty retrieval, so only intent errors are attributable to it.
    candidates = []
    for step in range(50, 100):
        thr = step / 100
        auto = [i for i, r in enumerate(rows) if not r["mnar"] and oof[i] >= thr]
        wrong = sum(rows[i]["ok"] == 0 for i in auto)
        unneeded_esc = sum(1 for i, r in enumerate(rows) if not r["mnar"] and oof[i] < thr and r["ok"] == 1)
        cost = COST_WRONG_AUTO * wrong + COST_ESCALATION * unneeded_esc
        candidates.append({"threshold": thr, "auto_responded": len(auto), "wrong_auto": wrong,
                           "unneeded_escalations": unneeded_esc, "cost": cost})
    best_cost = min(c["cost"] for c in candidates if c["threshold"] >= THRESHOLD_FLOOR)
    plateau = [c for c in candidates if c["threshold"] >= THRESHOLD_FLOOR and c["cost"] == best_cost]
    chosen = min(plateau, key=lambda c: c["threshold"])  # lowest on the min-cost plateau, >= floor
    ok_auto = [i for i, r in enumerate(rows) if not r["mnar"] and oof[i] >= chosen["threshold"]]
    auto_precision = sum(rows[i]["ok"] for i in ok_auto) / len(ok_auto) if ok_auto else None
    expected_auto = sum(1 for i in ok_auto if rows[i]["route"] == "auto_respond")

    config = {
        "derived_from": "data/development_tickets.json",
        "ticket_count": len(rows),
        "confidence_threshold": chosen["threshold"],
        "threshold_derivation": {
            "method": "scan 0.50-0.99 on out-of-fold calibrated confidence; minimise "
                      f"{COST_WRONG_AUTO}*wrong_auto_answers + {COST_ESCALATION}*unnecessary_escalations; "
                      f"candidates below {THRESHOLD_FLOOR} are excluded; ties resolve to the lowest threshold.",
            "tradeoff": "A wrong auto-answer reaches a customer (cost 5); an unnecessary escalation costs one "
                        "human review (cost 1). Costs use out-of-fold (held-out) predictions, not the "
                        "in-sample fit. The 0.80 floor keeps headroom for weaker LLM confidences. Urgency and answerable_from_docs do not feed "
                        "the router; no-passage retrieval handles unanswerable tickets.",
            "chosen": chosen,
            "auto_precision_at_threshold": None if auto_precision is None else round(auto_precision, 4),
            "auto_respond_with_expected_route_auto_respond": expected_auto,
            "auto_respond_total": len(ok_auto),
            "candidates_at_selected_neighbourhood": [c for c in candidates if abs(c["threshold"] - chosen["threshold"]) < 0.035],
        },
        "must_not_auto_respond_classes": mnar_classes,
        "must_not_auto_respond_counts": {
            "flagged_tickets": flagged_total,
            "classes": mnar_counts,
            "classes_with_unflagged_tickets": mixed,
        },
        "calibration": final,
        "calibration_report": {
            "folds": N_FOLDS,
            "cross_validated_table": cv_table,
            "raw_table": raw_table,
            "max_abs_bin_error_pp_cross_validated": cv_max_err,
            "max_abs_bin_error_pp_raw": raw_max_err,
            "within_5pp": cv_max_err <= MAX_BIN_ERROR_PP,
            "note": "Raw confidences are out-of-fold: the offline tables are rebuilt from each training fold "
                    "(5 folds grouped by ticket body) and the held-out tickets are scored, so the map reflects "
                    "held-out agreement and its score margins, not the 100% in-sample fit. The shipped map is "
                    "an isotonic fit on those out-of-fold pairs; the table above is cross-validated again.",
            "oof_backend": backend,
        },
        "intent_accuracy": {
            "held_out": round(sum(r["ok"] for r in rows) / len(rows), 4),
            "in_sample": round(insample_acc, 4),
        },
        "urgency_accuracy": urgency_report,
        "precision_by_intent": precision,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(f"threshold={config['confidence_threshold']} mnar={mnar_classes} flagged={flagged_total}")
    print(f"cv max bin error {cv_max_err}pp (raw {raw_max_err}pp); held-out intent accuracy {sum(r['ok'] for r in rows)}/{len(rows)}, in-sample {insample_acc:.4f}; urgency {urgency_report}")
    print(f"wrote {OUTPUT_PATH}")
    return config


if __name__ == "__main__":
    main()
