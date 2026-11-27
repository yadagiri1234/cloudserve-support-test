"""Documentation retrieval (Requirement 4, 10.8).

The corpus is split into Passages with ``RecursiveCharacterTextSplitter``
(``chunk_size=800``, ``chunk_overlap=120``). Each Passage is keyed by the document's
``doc_id`` and a chunk identifier ``f"{doc_id}::{index}"``. Documents are identified
by ``doc_id`` only; the ``id`` field is never read.

Two backends share one ``search`` contract:

* ``ChromaBackend``: a persistent Chroma collection (cosine space) embedded with a
  sentence-transformers model (default ``all-MiniLM-L6-v2``). Score is cosine
  similarity, clipped to ``[0, 1]``.
* ``LexicalBackend``: an in-process keyword index used when the embedding model cannot
  be loaded or downloaded (Requirement 4.7, 10.8). Score is in ``[0, 1]``: an
  IDF-weighted share of the query terms found in the passage, blended with TF-IDF
  cosine similarity.

``Retriever.search`` returns at most ``top_k`` Passages in non-increasing score order
(ties broken by ``chunk_id``), and ``[]`` when no Passage reaches ``min_score``.
"""

from __future__ import annotations

import hashlib
import logging
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from src import config

logger = logging.getLogger(__name__)

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120
DEFAULT_MIN_SCORE = 0.25

BACKEND_CHROMA = "chroma"
BACKEND_LEXICAL = "lexical"


@dataclass
class Passage:
    doc_id: str
    chunk_id: str
    text: str
    score: float


@dataclass(frozen=True)
class _Chunk:
    doc_id: str
    chunk_id: str
    text: str  # verbatim slice of the document content (Requirement 4.3)
    index_text: str  # text used for scoring: document title + chunk text


# --- Chunking ---------------------------------------------------------------------------


def chunk_documents(documents: list[dict]) -> list[_Chunk]:
    """Split each document's ``content`` into chunks keyed ``doc_id::index``.

    Documents without a usable ``doc_id`` or with empty content are skipped.
    """
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks: list[_Chunk] = []
    seen: set[str] = set()
    for doc in documents:
        if not isinstance(doc, dict):
            continue
        doc_id = doc.get("doc_id")
        content = doc.get("content")
        if not isinstance(doc_id, str) or not doc_id.strip() or doc_id in seen:
            continue
        if not isinstance(content, str) or not content.strip():
            continue
        seen.add(doc_id)
        title = doc.get("title") if isinstance(doc.get("title"), str) else ""
        for index, piece in enumerate(splitter.split_text(content)):
            if not piece.strip():
                continue
            chunks.append(
                _Chunk(
                    doc_id=doc_id,
                    chunk_id=f"{doc_id}::{index}",
                    text=piece,
                    index_text=f"{title}\n\n{piece}" if title else piece,
                )
            )
    return chunks


# --- Backends ---------------------------------------------------------------------------


class _Backend(Protocol):
    name: str

    def score(self, query: str, limit: int) -> list[tuple[int, float]]:
        """Return ``(chunk_position, score)`` pairs, best first, scores in [0, 1]."""


_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    """a about above after again against all am an and any are as at be because been
    before being below between both but by can could did do does doing down during each
    few for from further had has have having he her here hers him his how i if in into is
    it its itself just me more most my no nor not now of off on once only or other our
    out over own same she should so some such than that the their them then there these
    they this those through to too under until up very was we were what when where which
    while who whom why will with would you your yours hi hello thanks thank please help
    get got im ive dont cant""".split()
)


def _tokenize(text: str) -> list[str]:
    tokens = []
    for tok in _TOKEN_RE.findall(text.lower()):
        if tok in _STOPWORDS or (len(tok) < 2 and not tok.isdigit()):
            continue
        # Light stemming so "limits"/"limit" and "errors"/"error" match.
        if len(tok) > 4 and tok.endswith("ies"):
            tok = tok[:-3] + "y"
        elif len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
            tok = tok[:-1]
        tokens.append(tok)
    return tokens


class LexicalBackend:
    """In-process TF-IDF keyword index (no model, no network)."""

    name = BACKEND_LEXICAL
    COVERAGE_WEIGHT = 0.8

    def __init__(self, chunks: list[_Chunk]):
        self._tfs = [Counter(_tokenize(c.index_text)) for c in chunks]
        n = len(chunks)
        df: Counter[str] = Counter()
        for tf in self._tfs:
            df.update(tf.keys())
        self._n = n
        self._idf = {t: math.log((1 + n) / (1 + d)) + 1.0 for t, d in df.items()}
        self._unknown_idf = math.log(1 + n) + 1.0
        self._norms = [
            math.sqrt(sum((1 + math.log(c)) ** 2 * self._idf[t] ** 2 for t, c in tf.items()))
            or 1.0
            for tf in self._tfs
        ]

    def score(self, query: str, limit: int) -> list[tuple[int, float]]:
        q_terms = set(_tokenize(query))
        if not q_terms or self._n == 0:
            return []
        q_idf = {t: self._idf.get(t, self._unknown_idf) for t in q_terms}
        q_total = sum(q_idf.values())
        q_norm = math.sqrt(sum(w * w for w in q_idf.values())) or 1.0
        results: list[tuple[int, float]] = []
        for pos, tf in enumerate(self._tfs):
            matched = [t for t in q_terms if t in tf]
            if not matched:
                continue
            coverage = sum(q_idf[t] for t in matched) / q_total
            dot = sum((1 + math.log(tf[t])) * self._idf[t] * q_idf[t] for t in matched)
            cosine = dot / (self._norms[pos] * q_norm)
            s = self.COVERAGE_WEIGHT * coverage + (1 - self.COVERAGE_WEIGHT) * cosine
            results.append((pos, min(1.0, max(0.0, s))))
        results.sort(key=lambda r: -r[1])
        return results[:limit]


class ChromaBackend:
    """Persistent Chroma collection embedded with a sentence-transformers model."""

    name = BACKEND_CHROMA

    def __init__(self, chunks: list[_Chunk], embedding_model: str, chroma_path: Path):
        # Raises if the model cannot be loaded or downloaded; Retriever falls back.
        from sentence_transformers import SentenceTransformer

        import chromadb
        from chromadb.config import Settings

        self._model = SentenceTransformer(embedding_model)
        chroma_path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(chroma_path), settings=Settings(anonymized_telemetry=False)
        )
        fingerprint = hashlib.sha256(
            "\x1f".join([embedding_model, str(CHUNK_SIZE), str(CHUNK_OVERLAP)]
                        + [f"{c.chunk_id}\x1e{c.index_text}" for c in chunks]).encode("utf-8")
        ).hexdigest()[:16]
        name = f"corpus_{fingerprint}"
        self._collection = client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}, embedding_function=None
        )
        self._positions = {c.chunk_id: pos for pos, c in enumerate(chunks)}
        if chunks and self._collection.count() != len(chunks):
            embeddings = self._model.encode(
                [c.index_text for c in chunks], normalize_embeddings=True
            ).tolist()
            self._collection.upsert(
                ids=[c.chunk_id for c in chunks],
                embeddings=embeddings,
                documents=[c.text for c in chunks],
                metadatas=[{"doc_id": c.doc_id} for c in chunks],
            )
        self._size = len(chunks)

    def score(self, query: str, limit: int) -> list[tuple[int, float]]:
        if self._size == 0 or not query.strip():
            return []
        emb = self._model.encode([query], normalize_embeddings=True).tolist()
        res = self._collection.query(
            query_embeddings=emb, n_results=min(limit, self._size), include=["distances"]
        )
        out: list[tuple[int, float]] = []
        for chunk_id, dist in zip(res["ids"][0], res["distances"][0]):
            pos = self._positions.get(chunk_id)
            if pos is None:  # stale entry not in the current corpus (Requirement 4.3)
                continue
            out.append((pos, min(1.0, max(0.0, 1.0 - float(dist)))))
        return out


# --- Retriever --------------------------------------------------------------------------


class Retriever:
    """Corpus retriever with a Chroma backend and a lexical fallback."""

    def __init__(
        self,
        documents: list[dict],
        embedding_model: str | None = config.EMBEDDING_MODEL,
        chroma_path: Path | str | None = None,
    ):
        self._chunks = chunk_documents(documents)
        self.doc_count = len({c.doc_id for c in self._chunks})
        self._backend: _Backend
        if embedding_model:
            try:
                path = config.resolve_path(chroma_path) if chroma_path else config.CHROMA_PATH
                self._backend = ChromaBackend(self._chunks, embedding_model, path)
            except Exception as exc:  # noqa: BLE001 - any load/download failure degrades
                logger.warning(
                    "Embedding model %r unavailable (%s: %s); using lexical index.",
                    embedding_model, type(exc).__name__, exc,
                )
                self._backend = LexicalBackend(self._chunks)
        else:
            self._backend = LexicalBackend(self._chunks)

    @property
    def backend(self) -> str:
        return self._backend.name

    def search(
        self,
        query: str,
        top_k: int = config.RETRIEVAL_TOP_K,
        min_score: float = DEFAULT_MIN_SCORE,
    ) -> list[Passage]:
        if not isinstance(query, str) or not query.strip() or top_k <= 0:
            return []
        top_k = min(top_k, config.RETRIEVAL_TOP_K)  # never more than RETRIEVAL_TOP_K
        try:
            scored = self._backend.score(query, top_k)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Retrieval failed (%s: %s); returning no passages.",
                           type(exc).__name__, exc)
            return []
        passages = [
            Passage(
                doc_id=self._chunks[pos].doc_id,
                chunk_id=self._chunks[pos].chunk_id,
                text=self._chunks[pos].text,
                score=round(score, 6),
            )
            for pos, score in scored
            if score >= min_score
        ]
        passages.sort(key=lambda p: (-p.score, p.chunk_id))
        return passages[:top_k]
