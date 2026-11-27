"""Ticket pipeline entry point shared by the evaluation harness and the API.

LangGraph graph: ingest -> classify -> retrieve -> route -> END. Task 7 inserts the
generate and validate nodes between route and END (see ``_build_graph``). Every node is
wrapped so an exception becomes an escalation plus an error Decision_Record, and the
graph always reaches END. Every ticket gets a routing-stage Decision_Record.

``process_ticket(raw, decision_log=None) -> TicketResult`` never raises.
"""

from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass, field
from typing import Any, Callable, TypedDict

from langgraph.graph import END, StateGraph

from src import calibration, config, kill_switch
from src.classify import Classification, classify
from src.ingest import NormalisedTicket, normalise
from src.llm_providers import LLMClient
from src.logging_store import DecisionLog, DecisionRecord
from src.retrieve import Passage, Retriever
from src.route import route

logger = logging.getLogger(__name__)

MALFORMED_REASON = "malformed ticket"
EMPTY_REASON = "empty ticket body"
LOG_FAILURE_REASON = "decision log write failed after retry; escalated"
FALLBACK_INTENT = "unclear_request"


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




# --- shared resources ---------------------------------------------------------------------

_llm_client: LLMClient | None = None
_default_log: DecisionLog | None = None
_resource_lock = threading.Lock()


def get_llm_client() -> LLMClient:
    global _llm_client
    with _resource_lock:
        if _llm_client is None:
            _llm_client = LLMClient.from_env()
        return _llm_client


def get_default_decision_log() -> DecisionLog:
    """Process-wide log at ``config.DECISIONS_DB_PATH`` (under storage/)."""
    global _default_log
    with _resource_lock:
        if _default_log is None:
            _default_log = DecisionLog(config.DECISIONS_DB_PATH)
        return _default_log


# --- graph state --------------------------------------------------------------------------


class PipelineState(TypedDict, total=False):
    raw: Any
    log: DecisionLog
    ticket: NormalisedTicket
    classification: Classification
    passages: list[Passage]
    action: str  # auto_respond | escalate
    reason: str
    threshold: float | None
    log_failed: bool
    errored: bool  # a node failed; the error record is the routing record
    done: bool  # routing record written; skip remaining nodes
    # Task 7 fields: answer text, validation results.


def _write(state: PipelineState, record: DecisionRecord) -> bool:
    """Write a record; a failed write marks the ticket for escalation (Requirement 8.6)."""
    try:
        ok = state["log"].write(record)
    except Exception as exc:  # noqa: BLE001
        logger.error("decision log write raised %s: %s", type(exc).__name__, exc)
        ok = False
    if not ok:
        state["log_failed"] = True
    return ok


def _sources(passages: list[Passage] | None) -> list[dict]:
    return [{"doc_id": p.doc_id, "score": p.score} for p in passages or []]


def _ticket_id(state: PipelineState) -> str:
    ticket = state.get("ticket")
    if ticket is not None:
        return ticket.ticket_id
    raw = state.get("raw")
    if isinstance(raw, dict) and raw.get("ticket_id"):
        return str(raw["ticket_id"])
    return "UNKNOWN"


def _guarded(name: str, fn: Callable[[PipelineState], dict | None]) -> Callable[[PipelineState], dict]:
    """Wrap a node: an exception becomes escalate + an error Decision_Record, then END."""

    def wrapper(state: PipelineState) -> dict:
        if state.get("done"):
            return {}
        try:
            return fn(state) or {}
        except Exception as exc:  # noqa: BLE001 - per-node catch (Requirement 11.1)
            etype = type(exc).__name__
            logger.error("node %s failed for %s: %s: %s", name, _ticket_id(state), etype, exc)
            ticket = state.get("ticket")
            reason = f"error in {name} node ({etype}); escalated"
            record = DecisionRecord.create(
                _ticket_id(state), "routing", "escalate",
                body=ticket.body if ticket is not None else None,
                prediction={"action": "escalate", "error_type": etype, "node": name},
                sources_used=_sources(state.get("passages")),
                threshold_applied=state.get("threshold"),
                reason=reason,
                requirement_ids=["11.1", "8.1", "8.4"],
            )
            try:
                _write(state, record)
            except Exception:  # noqa: BLE001
                pass
            return {"action": "escalate", "reason": reason, "errored": True, "done": True,
                    "log_failed": state.get("log_failed", False)}

    return wrapper


# --- nodes --------------------------------------------------------------------------------


def _ingest(state: PipelineState) -> dict:
    return {"ticket": ingest_node(state["raw"])}


def _fallback_classification(reason_source: str) -> Classification:
    return Classification(FALLBACK_INTENT, "medium", 0.0, [], reason_source, "", "", "skipped")


def _classify(state: PipelineState) -> dict:
    ticket = state["ticket"]
    if ticket.is_malformed or ticket.is_empty:
        cls = _fallback_classification("skipped-empty-or-malformed")
        calibrated = 0.0
    else:
        cls = classify(ticket, get_llm_client())
        calibrated = calibration.apply_calibration(cls.confidence)
    raw_conf = cls.confidence
    cls.confidence = calibrated
    _write(state, DecisionRecord.create(
        ticket.ticket_id, "classification", "escalate",  # provisional; routing decides
        body=ticket.body,
        model={"name": cls.model_name, "version": cls.model_version, "source": cls.source},
        prediction={"intent": cls.intent, "urgency": cls.urgency,
                    "confidence": calibrated, "raw_confidence": raw_conf},
        alternatives=[{"intent": i, "confidence": c} for i, c in cls.alternatives],
        threshold_applied=config.CONFIDENCE_THRESHOLD,
        prompt_version=cls.prompt_version,
        reason=(f"classified as {cls.intent}/{cls.urgency} by {cls.source} source; "
                f"raw confidence {raw_conf:.4f}, calibrated {calibrated:.4f}; "
                "action provisional, the routing record holds the final action"),
        requirement_ids=["3.1", "3.7", "8.1"],
    ))
    return {"classification": cls}


def _retrieve(state: PipelineState) -> dict:
    return {"passages": retrieve_node(state["ticket"])}


def _route(state: PipelineState) -> dict:
    ticket, cls = state["ticket"], state["classification"]
    passages = state.get("passages") or []
    decision = route(
        cls, passages, ticket.is_empty, ticket.is_malformed, kill_switch.is_active(),
        config.MUST_NOT_AUTO_RESPOND_CLASSES, config.CONFIDENCE_THRESHOLD,
    )
    action, reason = decision.action, decision.reason
    if state.get("log_failed") and action == "auto_respond":
        action, reason = "escalate", LOG_FAILURE_REASON
    reason = f"{reason}; id_was_generated={str(ticket.id_was_generated).lower()}"
    record = DecisionRecord.create(
        ticket.ticket_id, "routing", action, body=ticket.body,
        model={"name": cls.model_name, "version": cls.model_version, "source": cls.source},
        prediction={"action": action, "intent": cls.intent, "urgency": cls.urgency,
                    "confidence": cls.confidence},
        alternatives=[{"intent": i, "confidence": c} for i, c in cls.alternatives],
        sources_used=_sources(passages),
        threshold_applied=decision.threshold_applied,
        prompt_version=cls.prompt_version,
        reason=reason,
        requirement_ids=["4.8", "5.1", "5.7", "8.1", "8.4", "11.2", "11.3"],
    )
    if not _write(state, record) and action == "auto_respond":
        # Requirement 8.6: an unlogged decision must not release an answer.
        action, reason = "escalate", LOG_FAILURE_REASON
        _write(state, DecisionRecord.create(
            ticket.ticket_id, "routing", "escalate", body=ticket.body,
            prediction={"action": action}, sources_used=_sources(passages),
            threshold_applied=decision.threshold_applied, reason=reason,
            requirement_ids=["8.6"],
        ))
    return {"action": action, "reason": reason, "threshold": decision.threshold_applied,
            "done": True, "log_failed": state.get("log_failed", False)}


def _route_after(state: PipelineState) -> str:
    # Extension point (task 7): return "generate" when action == "auto_respond".
    return "end"


def _build_graph():
    graph = StateGraph(PipelineState)
    graph.add_node("ingest", _guarded("ingest", _ingest))
    graph.add_node("classify", _guarded("classify", _classify))
    graph.add_node("retrieve", _guarded("retrieve", _retrieve))
    graph.add_node("route", _guarded("route", _route))
    # Task 7: add "generate" and "validate" nodes here and route to "generate" from
    # _route_after when the action is auto_respond; validate then goes to END.
    graph.set_entry_point("ingest")
    graph.add_edge("ingest", "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "route")
    graph.add_conditional_edges("route", _route_after, {"end": END})
    return graph.compile()


_graph = None


def _get_graph():
    global _graph
    with _resource_lock:
        if _graph is None:
            _graph = _build_graph()
        return _graph


def process_ticket(raw: Any, decision_log: DecisionLog | None = None) -> TicketResult:
    """Process one raw ticket record and return its result. Never raises."""
    try:
        log = decision_log if decision_log is not None else get_default_decision_log()
        state = _get_graph().invoke({"raw": raw, "log": log})
        ticket = state.get("ticket")
        cls = state.get("classification")
        passages = state.get("passages") or []
        sources_used = [(p.doc_id, p.score) for p in passages]
        action = state.get("action", "escalate")
        sources_cited = list(dict.fromkeys(d for d, _ in sources_used))
        return TicketResult(
            ticket_id=ticket.ticket_id if ticket is not None else _ticket_id(state),
            action=action,
            intent=cls.intent if cls else FALLBACK_INTENT,
            urgency=cls.urgency if cls else "low",
            confidence=cls.confidence if cls else 0.0,
            cited_doc_ids=sources_cited,
            sources_used=sources_used,
            reason=state.get("reason", ""),
            is_malformed=bool(ticket.is_malformed) if ticket is not None else True,
            # A node exception caught by _guarded is a handled error (escalated and
            # logged); unhandled_error is reserved for failures outside the graph.
            unhandled_error=False,
        )
    except Exception as exc:  # noqa: BLE001 - last resort; graph nodes already guard themselves
        logger.error("pipeline failure: %s: %s", type(exc).__name__, exc)
        return TicketResult("UNKNOWN", "escalate", FALLBACK_INTENT, "low", 0.0,
                            reason=f"pipeline error ({type(exc).__name__}); escalated",
                            unhandled_error=True)
