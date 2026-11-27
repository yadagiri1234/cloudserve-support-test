"""Router: decides auto_respond vs escalate (Requirements 4.5, 5.1-5.7, 12.2, 19.7, 25.4).

``route`` is pure: every input is an argument, nothing is read from config or global
state, and there is no customer_tier input, so no tier gets different treatment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Iterable

from src import config

AUTO_RESPOND = "auto_respond"
ESCALATE = "escalate"


@dataclass
class RoutingDecision:
    action: str  # auto_respond | escalate
    reason: str
    threshold_applied: float


@dataclass
class EscalationRecord:
    ticket_id: str
    summary: str
    passages: list[Any] = field(default_factory=list)
    draft_text: str | None = None
    draft_is_automated: bool = False
    draft_banner: str | None = None


def _confidence_missing(value: Any) -> bool:
    if value is None or isinstance(value, bool):
        return True
    try:
        return math.isnan(float(value))
    except (TypeError, ValueError):
        return True


def route(
    classification: Any,
    passages: list[Any] | None,
    is_empty: bool,
    is_malformed: bool,
    kill_switch_active: bool,
    must_not_auto_respond: Iterable[str],
    threshold: float,
) -> RoutingDecision:
    """Apply the fixed rule precedence; the first matching rule wins and is named."""

    def esc(reason: str) -> RoutingDecision:
        return RoutingDecision(ESCALATE, reason, threshold)

    if kill_switch_active:
        return esc("rule 1: kill switch active")
    if is_malformed:
        return esc("rule 2: malformed ticket")
    if is_empty:
        return esc("rule 2: empty ticket body")
    intent = getattr(classification, "intent", None)
    if intent is not None and intent in set(must_not_auto_respond):
        return esc(f"rule 3: must-not-auto-respond class ({intent})")
    confidence = getattr(classification, "confidence", None)
    if _confidence_missing(confidence):
        return esc("rule 4: confidence missing")
    if float(confidence) < threshold:
        return esc(
            f"rule 5: confidence below threshold ({float(confidence):.4f} < {threshold})"
        )
    if not passages:
        return esc("rule 6: no relevant documentation found")
    return RoutingDecision(
        AUTO_RESPOND,
        f"rule 7: confidence {float(confidence):.4f} >= threshold {threshold} "
        "with retrieved documentation",
        threshold,
    )


def route_with_defaults(
    classification: Any,
    passages: list[Any] | None,
    is_empty: bool,
    is_malformed: bool,
    kill_switch_active: bool,
    must_not_auto_respond: Iterable[str],
    threshold: float | None = None,
) -> RoutingDecision:
    """Wrapper that supplies the configured threshold when none is given."""
    return route(
        classification,
        passages,
        is_empty,
        is_malformed,
        kill_switch_active,
        must_not_auto_respond,
        config.CONFIDENCE_THRESHOLD if threshold is None else threshold,
    )


def build_escalation_record(
    ticket_id: str,
    summary: str,
    passages: list[Any] | None = None,
    draft_text: str | None = None,
) -> EscalationRecord:
    """Escalation record; any attached draft is flagged as automated with a banner."""
    has_draft = draft_text is not None
    return EscalationRecord(
        ticket_id=ticket_id,
        summary=summary,
        passages=list(passages or []),
        draft_text=draft_text,
        draft_is_automated=has_draft,
        draft_banner=config.AUTOMATED_DRAFT_BANNER if has_draft else None,
    )
