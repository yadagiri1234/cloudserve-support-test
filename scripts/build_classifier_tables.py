"""Derive ``config/offline_classifier.json`` from the DEVELOPMENT tickets only.

Usage: python scripts/build_classifier_tables.py [--no-embeddings]

Never reads ``validation_tickets.json``. Deterministic given the same data and model.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config  # noqa: E402
from src.classify import TABLES_PATH, URGENCY_LEVELS, _tfidf, _ticket_text, tokenize  # noqa: E402

DEV_PATH = config.DATA_DIR / "development_tickets.json"
TOP_TERMS = 250
MIN_DF = 2
URGENCY_C = 0.1  # chosen by grouped 5-fold CV on dev (0.03/0.1/0.3 compared)
URGENCY_PRUNE = 0.01


class _T:  # minimal ticket stand-in with the attributes classify reads
    def __init__(self, rec: dict):
        self.subject, self.body = rec.get("subject", ""), rec.get("body", "")


def _normalise(vec: dict[str, float]) -> dict[str, float]:
    norm = math.sqrt(sum(v * v for v in vec.values()))
    return {t: v / norm for t, v in vec.items()} if norm else {}


def _centroids(docs: list[dict[str, int]], labels: list[str], idf: dict[str, float], top: int) -> dict:
    sums: dict[str, dict[str, float]] = {}
    for counts, label in zip(docs, labels):
        vec = _normalise({t: (1 + math.log(c)) * idf[t] for t, c in counts.items() if t in idf})
        acc = sums.setdefault(label, {})
        for t, v in vec.items():
            acc[t] = acc.get(t, 0.0) + v
    out = {}
    for label, acc in sums.items():
        best = sorted(acc.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
        out[label] = {t: round(v, 6) for t, v in _normalise(dict(best)).items()}
    return out


def _urgency_linear(texts: list[str], intents: list[str], urgencies: list[str], idf: dict) -> dict:
    """Multinomial logistic regression over tf-idf terms plus the intent one-hot (dev data only).

    Held-out (5-fold, grouped by ticket body) urgency accuracy is a few points above the
    per-intent prior, so it replaces the centroid score; weights are stored as plain JSON and
    scored with plain Python at run time (no sklearn needed offline).
    """
    from sklearn.feature_extraction import DictVectorizer
    from sklearn.linear_model import LogisticRegression

    rows = []
    for text, intent in zip(texts, intents):
        feats = dict(_tfidf(tokenize(text), idf))
        feats["intent=" + intent] = 1.0
        rows.append(feats)
    vec = DictVectorizer()
    x = vec.fit_transform(rows)
    model = LogisticRegression(C=URGENCY_C, max_iter=5000).fit(x, urgencies)
    names = vec.get_feature_names_out()
    weights: dict[str, dict[str, float]] = {}
    for k, level in enumerate(model.classes_):
        weights[str(level)] = {
            str(n): round(float(w), 4) for n, w in zip(names, model.coef_[k]) if abs(w) >= URGENCY_PRUNE
        }
    bias = {str(lv): round(float(b), 4) for lv, b in zip(model.classes_, model.intercept_)}
    return {"weights": weights, "bias": bias, "C": URGENCY_C}


def build(use_embeddings: bool = True) -> dict:
    records = json.loads(DEV_PATH.read_text(encoding="utf-8"))
    return build_tables(records, use_embeddings)


def build_tables(records: list[dict], use_embeddings: bool = True, embeddings=None) -> dict:
    """Build the tables from ``records`` (dev tickets or a CV training fold).

    ``embeddings`` optionally supplies pre-computed normalised embeddings aligned with
    ``records`` so cross-validation does not re-encode.
    """
    texts = [_ticket_text(_T(r)) for r in records]
    intents = [r["labels"]["intent"] for r in records]
    urgencies = [r["labels"]["urgency"] for r in records]
    docs: list[dict[str, int]] = []
    for text in texts:
        counts: dict[str, int] = {}
        for tok in tokenize(text):
            counts[tok] = counts.get(tok, 0) + 1
        docs.append(counts)
    df: dict[str, int] = {}
    for counts in docs:
        for tok in counts:
            df[tok] = df.get(tok, 0) + 1
    n = len(docs)
    idf = {t: round(math.log((1 + n) / (1 + d)) + 1.0, 6) for t, d in sorted(df.items()) if d >= MIN_DF}

    intent_terms = _centroids(docs, intents, idf, TOP_TERMS)
    urgency_terms = _centroids(docs, urgencies, idf, TOP_TERMS)

    # Urgency prior per intent (add-one smoothed) and global.
    global_counts = {lv: urgencies.count(lv) + 1 for lv in URGENCY_LEVELS}
    total = sum(global_counts.values())
    global_prior = {lv: round(c / total, 6) for lv, c in global_counts.items()}
    intent_prior = {}
    for intent in sorted(set(intents)):
        sub = [u for i, u in zip(intents, urgencies) if i == intent]
        counts = {lv: sub.count(lv) + 1 for lv in URGENCY_LEVELS}
        tot = sum(counts.values())
        intent_prior[intent] = {lv: round(c / tot, 6) for lv, c in counts.items()}

    tables = {
        "source": "data/development_tickets.json",
        "idf": idf,
        "intents": {i: {"terms": intent_terms[i]} for i in sorted(intent_terms)},
        "urgency": {
            "terms": urgency_terms,
            "global_prior": global_prior,
            "intent_prior": intent_prior,
            "keyword_gain": 1.0,
        },
        "embedding_model": None,
    }
    tables["urgency"]["linear"] = _urgency_linear(texts, intents, urgencies, idf)
    if use_embeddings:
        from sentence_transformers import SentenceTransformer

        if embeddings is None:
            model = SentenceTransformer(config.EMBEDDING_MODEL, local_files_only=True)
            embeddings = model.encode(texts, normalize_embeddings=True)
        emb = embeddings
        for intent in tables["intents"]:
            rows = [e for e, i in zip(emb, intents) if i == intent]
            mean = [float(sum(col)) / len(rows) for col in zip(*rows)]
            norm = math.sqrt(sum(v * v for v in mean)) or 1.0
            tables["intents"][intent]["centroid"] = [round(v / norm, 6) for v in mean]
        tables["embedding_model"] = config.EMBEDDING_MODEL
    digest = hashlib.sha256(json.dumps(tables, sort_keys=True).encode()).hexdigest()[:10]
    tables["version"] = f"offline-{digest}"
    return tables


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-embeddings", action="store_true")
    args = parser.parse_args()
    tables = build(use_embeddings=not args.no_embeddings)
    TABLES_PATH.parent.mkdir(parents=True, exist_ok=True)
    TABLES_PATH.write_text(json.dumps(tables, sort_keys=True, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {TABLES_PATH} version={tables['version']} embeddings={bool(tables['embedding_model'])}")


if __name__ == "__main__":
    main()
