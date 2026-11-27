"""Ticket pipeline entry point shared by the evaluation harness and the API.

This is the stub version: every ticket is escalated. Later tasks replace the stub
stage by stage (ingest, retrieve, classify, route, generate, validate) while keeping
the ``process_ticket(raw) -> TicketResult`` contract unchanged.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

STUB_REASON = "stub pipeline: all tickets escalate"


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


def process_ticket(raw: Any) -> TicketResult:
    """Process one raw ticket record and return its result. Never raises."""
    is_malformed = not isinstance(raw, dict)
    ticket_id = ""
    if not is_malformed:
        value = raw.get("ticket_id")
        if value is not None and str(value).strip():
            ticket_id = str(value)
    if not ticket_id:
        ticket_id = f"GEN-{uuid.uuid4().hex[:12]}"
    reason = "malformed ticket entry" if is_malformed else STUB_REASON
    return TicketResult(
        ticket_id=ticket_id,
        action="escalate",
        intent="unclear_request",
        urgency="low",
        confidence=0.0,
        cited_doc_ids=[],
        reason=reason,
        is_malformed=is_malformed,
    )
