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
import time
from dataclasses import dataclass, field
from typing import Any, Callable, TypedDict

from langgraph.graph import END, StateGraph

from src import calibration, config, kill_switch, metrics
from src.classify import Classification, classify
from src.ingest import NormalisedTicket, normalise
from src.llm_providers import LLMClient
from src.generate import GeneratedAnswer, generate, generate_offline
from src.guardrails import GuardrailReport, run_guardrails
from src.llm_providers import OfflineModeError, ProviderUnavailableError
from src.logging_store import DecisionLog, DecisionRecord, build_input_summary
from src.retrieve import Passage, Retriever
from src.route import EscalationRecord, build_escalation_record, route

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
    # Task 7 outputs. ``action`` is "block" when a guardrail blocked a drafted answer;
    # ``final_action`` is always the last routing-stage action (auto_respond | escalate).
    final_action: str = ""
    customer_text: str = ""  # released answer; empty unless final_action == auto_respond
    citations: list[tuple[str, str]] = field(default_factory=list)
    guardrail_results: dict = field(default_factory=dict)
    escalation: EscalationRecord | None = None  # summary, sources, optional automated draft

    def __post_init__(self) -> None:
        if not self.final_action:
            self.final_action = "auto_respond" if self.action == "auto_respond" else "escalate"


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
    answer: GeneratedAnswer
    guardrail_report: GuardrailReport
    customer_text: str
    escalation: EscalationRecord
    blocked: bool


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
            "done": action != "auto_respond", "log_failed": state.get("log_failed", False)}


def _route_after(state: PipelineState) -> str:
    if state.get("action") == "auto_respond" and not state.get("done"):
        return "generate"
    return "end"


def _generate_after(state: PipelineState) -> str:
    return "end" if state.get("done") else "validate"


def _summary(state: PipelineState, reason: str) -> str:
    ticket, cls = state["ticket"], state.get("classification")
    head = f"{cls.intent}/{cls.urgency} ticket" if cls else "ticket"
    snippet = build_input_summary(ticket.body, 200)
    return f"{head}: {snippet} | escalated because: {reason}"


def _escalate_after_route(state: PipelineState, reason: str, draft_text: str | None = None,
                          *, requirement_ids: list[str] | None = None) -> dict:
    """Write the final routing-stage ``escalate`` record and finish the ticket.

    The record carries the drafted summary and sources; a draft (if any) is attached to the
    escalation record marked as an automated draft.
    """
    ticket, cls = state["ticket"], state["classification"]
    passages = state.get("passages") or []
    esc = build_escalation_record(ticket.ticket_id, _summary(state, reason), passages, draft_text)
    _write(state, DecisionRecord.create(
        ticket.ticket_id, "routing", "escalate", body=ticket.body,
        model={"name": cls.model_name, "version": cls.model_version, "source": cls.source},
        prediction={"action": "escalate", "intent": cls.intent, "urgency": cls.urgency,
                    "confidence": cls.confidence, "summary": esc.summary,
                    "draft_attached": draft_text is not None,
                    "draft_is_automated": esc.draft_is_automated,
                    "draft_banner": esc.draft_banner},
        sources_used=_sources(passages),
        threshold_applied=state.get("threshold"),
        prompt_version=cls.prompt_version,
        reason=reason,
        requirement_ids=requirement_ids or ["5.6", "6.5", "7.3", "8.4", "25.4"],
    ))
    return {"action": "escalate", "reason": reason, "escalation": esc, "done": True,
            "log_failed": state.get("log_failed", False)}


def _generate(state: PipelineState) -> dict:
    ticket = state["ticket"]
    passages = state.get("passages") or []
    client = get_llm_client()
    source, provider_note = "llm", ""
    try:
        if client.is_offline:
            raise OfflineModeError(f"offline mode: {client.offline_cause}")
        answer = generate(ticket, passages, client)
    except OfflineModeError:
        source = "offline"
        answer = generate_offline(ticket, passages)
    except ProviderUnavailableError as exc:
        # Requirement 9.5: both providers failed, so generation escalates.
        provider_note = exc.description
        answer = None
    if answer is None:
        reason = f"generation unavailable, both providers failed ({provider_note}); escalated"
        _write(state, DecisionRecord.create(
            ticket.ticket_id, "generation", "escalate", body=ticket.body,
            model={"name": "none", "source": "failed"},
            prediction={"could_answer": False, "provider_failure": provider_note},
            sources_used=_sources(passages), threshold_applied=state.get("threshold"),
            reason=reason, requirement_ids=["9.5", "6.5"],
        ))
        return _escalate_after_route(state, reason, requirement_ids=["9.5", "5.6", "8.4"])

    ok = answer.could_answer and not answer.schema_failed
    if answer.schema_failed:
        reason = answer.failure_reason
    elif not answer.could_answer:
        reason = "generator could not answer from the retrieved documentation; escalated"
    else:
        reason = (f"answer generated by {source} generator with {len(answer.citations)} "
                  "citation(s)")
    logged = _write(state, DecisionRecord.create(
        ticket.ticket_id, "generation", "auto_respond" if ok else "escalate", body=ticket.body,
        model={"name": answer.model_name, "source": source},
        prediction={"could_answer": answer.could_answer, "schema_failed": answer.schema_failed,
                    "citations": [list(c) for c in answer.citations],
                    "dropped_citations": [list(c) for c in answer.dropped_citations]},
        sources_used=_sources(passages), threshold_applied=state.get("threshold"),
        prompt_version=answer.prompt_version, reason=reason,
        requirement_ids=["6.1", "6.4", "6.5", "6.6", "6.7", "8.1"],
    ))
    if not logged:
        return _escalate_after_route(state, LOG_FAILURE_REASON, requirement_ids=["8.6"])
    if not ok:
        return _escalate_after_route(state, reason, requirement_ids=["6.5", "6.6", "5.6", "8.4"])
    return {"answer": answer}


def _validate(state: PipelineState) -> dict:
    ticket, cls = state["ticket"], state["classification"]
    passages = state.get("passages") or []
    answer = state["answer"]
    report = run_guardrails(answer, ticket, passages, cls, state.get("threshold"))
    results = report.guardrail_results
    failed = [r.name for r in report.failed]

    def vrecord(action: str, reason: str) -> bool:
        return _write(state, DecisionRecord.create(
            ticket.ticket_id, "validation", action, body=ticket.body,
            model={"name": answer.model_name},
            prediction={"released": action == "auto_respond", "failed_guardrails": failed},
            sources_used=_sources(passages), threshold_applied=state.get("threshold"),
            prompt_version=answer.prompt_version, reason=reason,
            guardrail_results=results, requirement_ids=["7.3", "7.9", "25.2", "8.1"],
        ))

    if report.blocked:
        reason = f"blocked by guardrail(s): {', '.join(failed)}; escalated"
        vrecord("block", reason)
        out = _escalate_after_route(state, reason, answer.customer_text)
        out.update({"guardrail_report": report, "blocked": True})
        return out
    # Requirements 12.4 and 12.5: re-check the kill switch immediately before releasing.
    if kill_switch.is_active():
        reason = "kill switch activated before release; answer withheld; escalated"
        vrecord("block", reason)
        out = _escalate_after_route(state, reason, answer.customer_text,
                                    requirement_ids=["12.4", "12.5", "8.4"])
        out.update({"guardrail_report": report, "blocked": True})
        return out
    if not vrecord("auto_respond", "all guardrails and the automated-label check passed"):
        out = _escalate_after_route(state, LOG_FAILURE_REASON, requirement_ids=["8.6"])
        out["guardrail_report"] = report
        return out
    return {"guardrail_report": report, "customer_text": answer.customer_text, "done": True}


def _build_graph():
    graph = StateGraph(PipelineState)
    graph.add_node("ingest", _guarded("ingest", _ingest))
    graph.add_node("classify", _guarded("classify", _classify))
    graph.add_node("retrieve", _guarded("retrieve", _retrieve))
    graph.add_node("route", _guarded("route", _route))
    graph.add_node("generate", _guarded("generate", _generate))
    graph.add_node("validate", _guarded("validate", _validate))
    graph.set_entry_point("ingest")
    graph.add_edge("ingest", "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "route")
    graph.add_conditional_edges("route", _route_after, {"generate": "generate", "end": END})
    graph.add_conditional_edges("generate", _generate_after, {"validate": "validate", "end": END})
    graph.add_edge("validate", END)
    return graph.compile()


_graph = None


def _get_graph():
    global _graph
    with _resource_lock:
        if _graph is None:
            _graph = _build_graph()
        return _graph


def _record_metrics(result: TicketResult, channel: str, cls: Classification | None,
                    started: float) -> None:
    """Record per-ticket metrics once (Requirements 14.2-14.4, 12.8). Never raises.

    PII, guardrail, provider-failure and log-write counters are incremented at their own
    call sites and are deliberately not touched here.
    """
    try:
        metrics.TICKETS.labels(channel=channel or "unknown", outcome=result.action).inc()
        metrics.LATENCY.observe(max(0.0, time.perf_counter() - started))
        if cls is not None and cls.source != "skipped" and result.confidence is not None:
            metrics.CONFIDENCE.observe(min(1.0, max(0.0, float(result.confidence))))
        metrics.KILL_SWITCH_ACTIVE.set(1 if kill_switch.is_active() else 0)
        metrics.OFFLINE_MODE.set(1 if get_llm_client().is_offline else 0)
    except Exception as exc:  # noqa: BLE001 - metrics must never break ticket processing
        logger.debug("metrics recording failed: %s: %s", type(exc).__name__, exc)


def process_ticket(raw: Any, decision_log: DecisionLog | None = None) -> TicketResult:
    """Process one raw ticket record and return its result. Never raises."""
    started = time.perf_counter()
    channel_box: dict[str, Any] = {}
    result = _process_ticket(raw, decision_log, channel_box)
    _record_metrics(result, channel_box.get("channel", "unknown"), channel_box.get("cls"), started)
    return result


def _process_ticket(raw: Any, decision_log: DecisionLog | None,
                    channel_box: dict[str, Any]) -> TicketResult:
    try:
        log = decision_log if decision_log is not None else get_default_decision_log()
        state = _get_graph().invoke({"raw": raw, "log": log})
        ticket = state.get("ticket")
        cls = state.get("classification")
        channel_box["channel"] = ticket.channel if ticket is not None else "unknown"
        channel_box["cls"] = cls
        passages = state.get("passages") or []
        sources_used = [(p.doc_id, p.score) for p in passages]
        action = state.get("action", "escalate")
        sources_cited = list(dict.fromkeys(d for d, _ in sources_used))
        report = state.get("guardrail_report")
        answer = state.get("answer")
        blocked = bool(state.get("blocked"))
        final_action = "auto_respond" if action == "auto_respond" else "escalate"
        released = final_action == "auto_respond" and not blocked
        if released and not state.get("customer_text"):
            final_action, released = "escalate", False  # never report a release without text
        return TicketResult(
            ticket_id=ticket.ticket_id if ticket is not None else _ticket_id(state),
            action="block" if blocked else final_action,
            final_action=final_action,
            customer_text=state.get("customer_text", "") if released else "",
            citations=list(answer.citations) if (answer is not None and released) else [],
            guardrail_results=report.guardrail_results if report is not None else {},
            escalation=state.get("escalation"),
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
