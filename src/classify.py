"""Intent and urgency classification (Requirements 3.1-3.3, 3.5, 3.7, 10.2, 10.6).

``classify`` asks the LLM (prompt PR-01) for a JSON classification. Unparseable output or any
provider error is replaced by the deterministic ``classify_offline`` result with
``source="offline"``. ``classify_offline`` combines keyword (TF-IDF centroid cosine) scoring
with sentence-embedding centroid cosine; it falls back to pure keyword scoring when the
embedding model is not cached locally. Both tables come from ``config/offline_classifier.json``,
which ``scripts/build_classifier_tables.py`` derives from ``data/development_tickets.json``
only. Nothing is fitted at runtime, and no network call is made by the offline path.

The returned confidence is a raw score in [0, 1]; calibration is a separate step (task 5.12).
"""
from __future__ import annotations

import json
import logging
import math
import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from src import config
from src.llm_providers import LLMClient, ProviderUnavailableError
from src.prompts import load_prompt_by_id

logger = logging.getLogger(__name__)

FALLBACK_INTENT = "unclear_request"
URGENCY_LEVELS = ("low", "medium", "high")
TABLES_PATH = config.REPO_ROOT / "config" / "offline_classifier.json"

# Offline scoring parameters (tuned on development data only via grouped 5-fold CV, task 9.9).
MIN_SCORE = 0.12  # combined similarity an intent needs to be considered at all
KEYWORD_WEIGHT = 0.7  # share of the keyword score when embeddings are available
SOFTMAX_TEMPERATURE = 0.05  # sharpens similarity gaps into a [0, 1] raw confidence
MAX_ALTERNATIVES = 4
TICKET_OPEN, TICKET_CLOSE = "<customer_ticket>", "</customer_ticket>"

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_\-]*")
_STOPWORDS = frozenset(
    "a an the and or but if of to in on at for with from by is are was were be been it its this "
    "that these those i we you they our your my me us can could would should do does did not no "
    "have has had so as just any all some please hi hello thanks thank get got".split()
)


def tokenize(text: str) -> list[str]:
    """Lower-cased unigrams and adjacent-pair bigrams with stop words removed."""
    words = [w for w in _TOKEN_RE.findall((text or "").lower()) if w not in _STOPWORDS]
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


@dataclass
class Classification:
    intent: str
    urgency: str  # low|medium|high
    confidence: float  # 0..1 (raw score; calibrated by a later step)
    alternatives: list[tuple[str, float]] = field(default_factory=list)
    model_name: str = ""
    model_version: str = ""
    prompt_version: str = ""
    source: str = "offline"  # "llm" | "offline"


# --- offline tables -------------------------------------------------------------------------
@lru_cache(maxsize=1)
def load_tables() -> dict[str, Any]:
    with open(TABLES_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _embedder():
    """Return the cached sentence-embedding model, or ``None`` (never downloads)."""
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(config.EMBEDDING_MODEL, local_files_only=True)
    except Exception as exc:  # not installed, not cached, or unloadable
        logger.info("Embedding model unavailable for offline classifier (%s); keyword only.", type(exc).__name__)
        return None


def intent_classes() -> list[str]:
    return list(load_tables()["intents"])


def _tfidf(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts: dict[str, int] = {}
    for tok in tokens:
        if tok in idf:
            counts[tok] = counts.get(tok, 0) + 1
    vec = {t: (1.0 + math.log(c)) * idf[t] for t, c in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values()))
    return {t: v / norm for t, v in vec.items()} if norm else {}


def _cosine_sparse(vec: dict[str, float], centroid: dict[str, float]) -> float:
    if len(vec) > len(centroid):
        vec, centroid = centroid, vec
    return sum(v * centroid.get(t, 0.0) for t, v in vec.items())


def _softmax(scores: dict[str, float], temperature: float) -> dict[str, float]:
    top = max(scores.values())
    exps = {k: math.exp((v - top) / temperature) for k, v in scores.items()}
    total = sum(exps.values())
    return {k: e / total for k, e in exps.items()}


def _ticket_text(ticket: Any) -> str:
    subject = getattr(ticket, "subject", "") or ""
    body = getattr(ticket, "body", "") or ""
    return f"{subject}\n{body}".strip()


def _scale(value: float) -> float:
    return min(1.0, max(0.0, float(value)))


def score_intents(text: str, use_embeddings: bool = True) -> tuple[dict[str, float], bool]:
    """Return ``(similarity per intent, embeddings_used)``. Deterministic."""
    tables = load_tables()
    vec = _tfidf(tokenize(text), tables["idf"])
    keyword = {i: _cosine_sparse(vec, tables["intents"][i]["terms"]) for i in tables["intents"]}
    model = _embedder() if use_embeddings else None
    if model is None or not tables.get("embedding_model"):
        return keyword, False
    emb = model.encode([text], normalize_embeddings=True)[0].tolist()
    combined = {}
    for intent, entry in tables["intents"].items():
        centroid = entry.get("centroid")
        sim = sum(a * b for a, b in zip(emb, centroid)) if centroid else 0.0
        combined[intent] = KEYWORD_WEIGHT * keyword[intent] + (1 - KEYWORD_WEIGHT) * sim
    return combined, True


def score_urgency(text: str, intent: str) -> str:
    all_tables = load_tables()
    tables = all_tables["urgency"]
    vec = _tfidf(tokenize(text), all_tables["idf"])
    linear = tables.get("linear")
    if linear:  # logistic regression over tf-idf terms + intent one-hot (dev-trained)
        scores = {}
        for level in URGENCY_LEVELS:
            w = linear["weights"].get(level, {})
            scores[level] = (
                linear["bias"].get(level, 0.0)
                + sum(v * w.get(t, 0.0) for t, v in vec.items())
                + w.get("intent=" + intent, 0.0)
            )
        return max(URGENCY_LEVELS, key=lambda lv: (scores[lv], -URGENCY_LEVELS.index(lv)))
    scores = {}
    for level in URGENCY_LEVELS:
        prior = tables["intent_prior"].get(intent, {}).get(level, tables["global_prior"][level])
        scores[level] = math.log(max(prior, 1e-6)) + tables["keyword_gain"] * _cosine_sparse(
            vec, tables["terms"][level]
        )
    return max(URGENCY_LEVELS, key=lambda lv: (scores[lv], -URGENCY_LEVELS.index(lv)))


def classify_offline(ticket: Any) -> Classification:
    """Deterministic classifier: keyword scoring plus embedding similarity (no network)."""
    tables = load_tables()
    text = _ticket_text(ticket)
    name = "offline-keyword"
    try:
        sims, used_embeddings = score_intents(text)
        if used_embeddings:
            name = "offline-keyword+" + config.EMBEDDING_MODEL
    except Exception as exc:  # never raise (Requirement 3.3)
        logger.warning("Offline classifier scoring failed (%s)", type(exc).__name__)
        sims = {}
    version = tables.get("version", "offline-0")
    if not sims or max(sims.values()) < MIN_SCORE:
        return Classification(FALLBACK_INTENT, "medium", 0.0, [], name, version, _prompt_version(), "offline")
    probs = _softmax(sims, SOFTMAX_TEMPERATURE)
    ranked = sorted(probs.items(), key=lambda kv: (-kv[1], kv[0]))
    intent, confidence = ranked[0]
    alternatives = [(i, round(_scale(p), 6)) for i, p in ranked[1 : 1 + MAX_ALTERNATIVES]]
    return Classification(
        intent=intent,
        urgency=score_urgency(text, intent),
        confidence=round(_scale(confidence), 6),
        alternatives=alternatives,
        model_name=name,
        model_version=version,
        prompt_version=_prompt_version(),
        source="offline",
    )


# --- LLM path -------------------------------------------------------------------------------
def _prompt_version() -> str:
    try:
        return load_prompt_by_id("PR-01").prompt_version
    except Exception:
        return ""


def build_prompt(ticket: Any, template: str) -> str:
    """Place the ticket text in a delimited data block separate from the instructions."""
    text = _ticket_text(ticket)
    # Strip delimiter look-alikes so ticket text cannot close the data block early.
    text = re.sub(r"</?\s*customer_ticket\s*>", "", text, flags=re.IGNORECASE)
    intents = ", ".join(intent_classes())
    body = template.replace("{intent_classes}", intents)
    block = f"{TICKET_OPEN}\n{text}\n{TICKET_CLOSE}"
    return body.replace("{ticket_block}", block) if "{ticket_block}" in body else f"{body}\n\n{block}"


def parse_response(raw: str) -> dict[str, Any] | None:
    """Parse and validate the model's JSON. Return ``None`` when unusable."""
    if not isinstance(raw, str):
        return None
    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    classes = set(intent_classes())
    intent, urgency, conf = data.get("intent"), data.get("urgency"), data.get("confidence")
    if intent not in classes or urgency not in URGENCY_LEVELS:
        return None
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not math.isfinite(conf):
        return None
    if not 0.0 <= conf <= 1.0:
        return None
    alts: list[tuple[str, float]] = []
    raw_alts = data.get("alternatives", [])
    if not isinstance(raw_alts, list):
        return None
    for item in raw_alts:
        if isinstance(item, dict):
            name, score = item.get("intent"), item.get("confidence")
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            name, score = item
        else:
            return None
        if name not in classes or isinstance(score, bool) or not isinstance(score, (int, float)):
            return None
        if not math.isfinite(score) or not 0.0 <= score <= 1.0:
            return None
        if name != intent:
            alts.append((name, float(score)))
    alts.sort(key=lambda kv: (-kv[1], kv[0]))
    return {"intent": intent, "urgency": urgency, "confidence": float(conf), "alternatives": alts}


def classify(ticket: Any, llm_client: LLMClient) -> Classification:
    """Classify via the LLM; substitute the offline result on any failure. Never raises."""
    try:
        prompt = load_prompt_by_id("PR-01")
        result = llm_client.complete_detailed(
            build_prompt(ticket, prompt.text), prompt_version=prompt.prompt_version
        )
        parsed = parse_response(result.text)
        if parsed is None:
            logger.warning("Unparseable classification response; using offline classifier.")
            return classify_offline(ticket)
        return Classification(
            intent=parsed["intent"],
            urgency=parsed["urgency"],
            confidence=parsed["confidence"],
            alternatives=parsed["alternatives"],
            model_name=result.model,
            model_version=result.provider,
            prompt_version=prompt.prompt_version,
            source="llm",
        )
    except ProviderUnavailableError as exc:  # includes OfflineModeError
        logger.info("Provider unavailable for classification (%s); using offline classifier.", exc)
    except Exception as exc:
        logger.warning("Classification failed (%s); using offline classifier.", type(exc).__name__)
    try:
        return classify_offline(ticket)
    except Exception:  # last resort: honour Requirement 3.3
        return Classification(FALLBACK_INTENT, "medium", 0.0, [], "offline-keyword", "", _prompt_version(), "offline")
