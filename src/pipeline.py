"""Ticket pipeline entry point shared by the evaluation harness and the API.

This is the stub version: every ticket is escalated. Later tasks replace the stub
stage by stage (ingest, retrieve, classify, route, generate, validate) while keeping
the ``process_ticket(raw) -> TicketResult`` contract unchanged.
"""

from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass, field
from typing import Any

from src import config
from src.ingest import NormalisedTicket, normalise
from src.retrieve import Passage, Retriever

logger = logging.getLogger(__name__)

STUB_REASON = "stub pipeline: all tickets escalate"
MALFORMED_REASON = "malformed ticket"
EMPTY_REASON = "empty ticket body"


@dataclass
class TicketResult:
    ticket_id: str
    action: str  # auto_respond | escalate | block
    intent: str
    urgency: str
    confidence: float | None
    cited_doc_ids: list[str] = field(default_factory=list)
    # (doc_id, score) pairs exactly as retrieved, best first (Requirement 4.8).
    sources_used: list[tuple[str, float]] = field(default_factory=list)
    reason: str = ""
    is_malformed: bool = False
    unhandled_error: bool = False
    # Filled by the harness: wall-clock seconds for this ticket.
    latency_seconds: float = 0.0


def ingest_node(raw: Any) -> NormalisedTicket:
    """Ingest node: normalise the raw record (never raises)."""
    return normalise(raw)


_retriever: Retriever | None = None
_retriever_failed = False
_retriever_lock = threading.Lock()


def get_retriever() -> Retriever | None:
    """Return the process-wide Retriever, building or opening the index on first use.

    Returns None when the corpus or index cannot be loaded; retrieval then yields no
    passages and tickets escalate. A failed build is not retried for the process.
    """
    global _retriever, _retriever_failed
    if _retriever is not None or _retriever_failed:
        return _retriever
    with _retriever_lock:
        if _retriever is None and not _retriever_failed:
            try:
                with open(config.CORPUS_PATH, "r", encoding="utf-8") as fh:
                    documents = json.load(fh)
                if not isinstance(documents, list):
                    raise ValueError("corpus must be a JSON array of documents")
                _retriever = Retriever(documents)
            except Exception as exc:  # noqa: BLE001 - retrieval must never crash a run
                _retriever_failed = True
                logger.warning("Retriever unavailable (%s: %s); no passages will be retrieved.",
                               type(exc).__name__, exc)
    return _retriever


def min_score_for(retriever: Retriever) -> float:
    """Minimum passage score: the config override, else the backend default."""
    if config.RETRIEVAL_MIN_SCORE is not None:
        return config.RETRIEVAL_MIN_SCORE
    if retriever.backend == "chroma":
        return config.RETRIEVAL_MIN_SCORE_EMBEDDING
    return config.RETRIEVAL_MIN_SCORE_LEXICAL


def retrieve_node(ticket: NormalisedTicket) -> list[Passage]:
    """Retrieve node: query is subject + body. Skipped for empty/malformed tickets.

    Never raises; any failure yields no passages.
    """
    if ticket.is_malformed or ticket.is_empty:
        return []
    try:
        retriever = get_retriever()
        if retriever is None:
            return []
        query = f"{ticket.subject}\n{ticket.body}"
        return retriever.search(
            query, top_k=config.RETRIEVAL_TOP_K, min_score=min_score_for(retriever)
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("Retrieval failed for %s (%s: %s)", ticket.ticket_id,
                       type(exc).__name__, exc)
        return []


def _route_stub(ticket: NormalisedTicket) -> tuple[str, str]:
    """Stub routing (escalate-all) with the design's reasons for malformed/empty tickets.

    Later tasks replace this with ``src.route.route``.
    """
    if ticket.is_malformed:
        reason = MALFORMED_REASON
    elif ticket.is_empty:
        reason = EMPTY_REASON
    else:
        reason = STUB_REASON
    return "escalate", f"{reason}; id_was_generated={str(ticket.id_was_generated).lower()}"


def process_ticket(raw: Any) -> TicketResult:
    """Process one raw ticket record and return its result. Never raises."""
    ticket = ingest_node(raw)
    passages = retrieve_node(ticket)
    sources_used = [(p.doc_id, p.score) for p in passages]
    cited = list(dict.fromkeys(doc_id for doc_id, _ in sources_used))
    action, reason = _route_stub(ticket)
    return TicketResult(
        ticket_id=ticket.ticket_id,
        action=action,
        intent="unclear_request",
        urgency="low",
        confidence=0.0,
        cited_doc_ids=cited,
        sources_used=sources_used,
        reason=reason,
        is_malformed=ticket.is_malformed,
    )