"""Ticket pipeline entry point shared by the evaluation harness and the API.

This is the stub version: every ticket is escalated. Later tasks replace the stub
stage by stage (ingest, retrieve, classify, route, generate, validate) while keeping
the ``process_ticket(raw) -> TicketResult`` contract unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.ingest import NormalisedTicket, normalise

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
    reason: str = ""
    is_malformed: bool = False
    unhandled_error: bool = False
    # Filled by the harness: wall-clock seconds for this ticket.
    latency_seconds: float = 0.0


def ingest_node(raw: Any) -> NormalisedTicket:
    """Ingest node: normalise the raw record (never raises)."""
    return normalise(raw)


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
    action, reason = _route_stub(ticket)
    return TicketResult(
        ticket_id=ticket.ticket_id,
        action=action,
        intent="unclear_request",
        urgency="low",
        confidence=0.0,
        cited_doc_ids=[],
        reason=reason,
        is_malformed=ticket.is_malformed,
    )