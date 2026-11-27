"""FastAPI service: ticket submission, health, and Prometheus metrics.

Requirements 13.1-13.6 and 14.1. Start with ``python -m src.api`` (host and port from
``API_HOST`` / ``API_PORT``). The corpus is loaded and the index built or opened in the
lifespan startup, before the app accepts requests.
"""

from __future__ import annotations

import hmac
import logging
import uuid
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import FastAPI, Header, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field

from src import config, kill_switch, pipeline
from src.logging_store import DecisionRecord
from src.metrics import CONTENT_TYPE_LATEST, render_metrics

logger = logging.getLogger(__name__)

REJECTION_REQUIREMENT_IDS = ["13.4", "8.1"]


class TicketIn(BaseModel):
    """Ticket request schema. ``channel`` and ``body`` are required."""

    model_config = ConfigDict(extra="ignore")

    channel: Literal["email", "chat", "docs_comment", "forum"]
    body: str
    ticket_id: str | None = None
    subject: str | None = None
    received_at: str | None = None
    customer_id: str | None = None
    customer_tier: str | None = None
    customer_region: str | None = None
    language_fluency: str | None = None


class Classification(BaseModel):
    intent: str
    urgency: str


class Citation(BaseModel):
    doc_id: str
    chunk_id: str


class TicketOut(BaseModel):
    """Response schema, identical for every channel."""

    ticket_id: str
    classification: Classification
    confidence: float | None
    action: Literal["auto_respond", "escalate"]
    answer: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    reason: str


class HealthOut(BaseModel):
    mode: Literal["online", "offline"]
    kill_switch_active: bool
    corpus_doc_count: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the corpus and build/open the index before accepting requests (13.5).
    retriever = pipeline.get_retriever()
    app.state.retriever = retriever
    app.state.corpus_doc_count = int(getattr(retriever, "doc_count", 0)) if retriever else 0
    pipeline.get_default_decision_log()
    pipeline.get_llm_client()
    logger.info("API ready: corpus_doc_count=%d", app.state.corpus_doc_count)
    yield


app = FastAPI(title="CloudServe Support Triage", lifespan=lifespan)


def _log_rejection(body: Any, errors: list[dict]) -> None:
    """Write a Decision_Record for a payload that failed schema validation (13.4)."""
    ticket_id = None
    text = None
    if isinstance(body, dict):
        if isinstance(body.get("ticket_id"), str) and body["ticket_id"].strip():
            ticket_id = body["ticket_id"].strip()
        if isinstance(body.get("body"), str):
            text = body["body"]
    ticket_id = ticket_id or f"REJ-{uuid.uuid4().hex[:12]}"
    fields = sorted({".".join(str(p) for p in e.get("loc", ())[1:]) or "body" for e in errors})
    reason = "rejected: invalid ticket payload (" + "; ".join(
        f"{'.'.join(str(p) for p in e.get('loc', ())[1:]) or 'body'}: {e.get('msg', '')}" for e in errors
    ) + ")"
    try:
        record = DecisionRecord.create(
            ticket_id, "routing", "escalate", text,
            reason=reason[:1000],
            prediction={"rejected": True, "invalid_fields": fields},
            requirement_ids=REJECTION_REQUIREMENT_IDS,
        )
        pipeline.get_default_decision_log().write(record)
    except Exception:  # noqa: BLE001 - the 422 response must still be returned
        logger.exception("failed to log payload rejection")


@app.exception_handler(RequestValidationError)
async def _validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = exc.errors()
    if request.url.path == "/tickets":
        _log_rejection(exc.body, errors)
    safe = [{k: v for k, v in e.items() if k not in ("ctx", "input")} for e in errors]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(safe)})


@app.post("/tickets", response_model=TicketOut)
def post_ticket(ticket: TicketIn) -> TicketOut:
    raw = ticket.model_dump(exclude_none=True)
    result = pipeline.process_ticket(raw, pipeline.get_default_decision_log())
    released = result.final_action == "auto_respond"
    return TicketOut(
        ticket_id=result.ticket_id,
        classification=Classification(intent=result.intent, urgency=result.urgency),
        confidence=result.confidence,
        action=result.final_action,
        answer=result.customer_text if released and result.customer_text else None,
        citations=[Citation(doc_id=d, chunk_id=c) for d, c in result.citations] if released else [],
        reason=result.reason,
    )


@app.get("/health", response_model=HealthOut)
def health(request: Request) -> HealthOut:
    return HealthOut(
        mode="offline" if pipeline.get_llm_client().is_offline else "online",
        kill_switch_active=kill_switch.is_active(),
        corpus_doc_count=getattr(request.app.state, "corpus_doc_count", 0),
    )


class KillSwitchIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    active: bool


class KillSwitchOut(BaseModel):
    kill_switch_active: bool


_PLACEHOLDER_TOKENS = {
    "changeme", "change-me", "change_me", "your-admin-token", "your_admin_token",
    "your-token-here", "replace-me", "replace_me", "placeholder", "todo", "secret", "admin",
}


def _admin_authorized(presented: str | None) -> bool:
    """Constant-time check of the admin token; unset or placeholder tokens reject all (12.6)."""
    expected = (config.ADMIN_TOKEN or "").strip()
    if not expected or expected.lower() in _PLACEHOLDER_TOKENS:
        return False
    if not presented:
        return False
    return hmac.compare_digest(presented.encode("utf-8"), expected.encode("utf-8"))


@app.post("/admin/kill-switch", response_model=KillSwitchOut)
def post_kill_switch(
    body: KillSwitchIn,
    admin_token: str | None = Header(default=None, alias="ADMIN_TOKEN"),
    actor: str | None = Header(default=None, alias="X-Actor"),
) -> Any:
    if not _admin_authorized(admin_token):
        return JSONResponse(status_code=401, content={"detail": "unauthorized"})
    who = (actor or "").strip()[:100] or "admin"
    state = kill_switch.set_active(body.active, who)
    return KillSwitchOut(kill_switch_active=state)


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=render_metrics(), media_type=CONTENT_TYPE_LATEST)


def main() -> None:
    import uvicorn

    logging.basicConfig(level=config.LOG_LEVEL)
    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)


if __name__ == "__main__":
    main()
