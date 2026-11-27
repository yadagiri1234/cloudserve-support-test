"""Persistent SQLite Decision_Log (Requirements 8.1-8.3, 8.5-8.8, 17.3)."""

from __future__ import annotations

import json
import logging
import sqlite3
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.pii import strip_pii

logger = logging.getLogger(__name__)

try:  # tolerant import: src.metrics is owned by another task
    from src.metrics import DECISION_LOG_WRITE_FAILURES as _WRITE_FAILURES
except Exception:  # ImportError, AttributeError, or anything raised on import
    _WRITE_FAILURES = None


def _count_write_failure() -> None:
    if _WRITE_FAILURES is None:
        return
    try:
        _WRITE_FAILURES.inc()
    except Exception:  # metrics must never break logging
        logger.debug("could not increment decision_log_write_failures_total", exc_info=True)


STAGES = ("classification", "routing", "generation", "validation")
ACTIONS = ("auto_respond", "escalate", "block")
FINAL_ACTIONS = ("auto_respond", "escalate")
INPUT_SUMMARY_MAX_CHARS = 300
NO_PROMPT_VERSION = "none"

_JSON_COLUMNS = ("model", "prediction", "alternatives", "sources_used", "guardrail_results", "requirement_ids")
_COLUMNS = (
    "decision_id", "timestamp", "ticket_id", "stage", "input_summary", "model", "prediction",
    "alternatives", "sources_used", "threshold_applied", "action_taken", "reason",
    "guardrail_results", "prompt_version", "requirement_ids",
)

_SCHEMA = f"""
CREATE TABLE IF NOT EXISTS decisions (
    decision_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    ticket_id TEXT NOT NULL,
    stage TEXT NOT NULL CHECK (stage IN ({", ".join(repr(s) for s in STAGES)})),
    input_summary TEXT NOT NULL,
    model TEXT NOT NULL,
    prediction TEXT NOT NULL,
    alternatives TEXT NOT NULL,
    sources_used TEXT NOT NULL,
    threshold_applied REAL,
    action_taken TEXT NOT NULL CHECK (action_taken IN ({", ".join(repr(a) for a in ACTIONS)})),
    reason TEXT NOT NULL,
    guardrail_results TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    requirement_ids TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_decisions_ticket ON decisions (ticket_id, stage);
"""


def build_input_summary(body: str | None, max_chars: int = INPUT_SUMMARY_MAX_CHARS, **pii_kwargs: Any) -> str:
    """Strip PII spans from ``body`` first, then truncate (so partial PII never survives)."""
    cleaned = " ".join(strip_pii(body, **pii_kwargs).split())
    return cleaned if len(cleaned) <= max_chars else cleaned[: max_chars - 3].rstrip() + "..."


@dataclass
class DecisionRecord:
    ticket_id: str
    stage: str
    action_taken: str
    input_summary: str = ""
    model: dict = field(default_factory=dict)
    prediction: dict = field(default_factory=dict)
    alternatives: list = field(default_factory=list)
    sources_used: list = field(default_factory=list)
    threshold_applied: float | None = None
    reason: str = ""
    guardrail_results: dict = field(default_factory=dict)
    prompt_version: str = NO_PROMPT_VERSION
    requirement_ids: list = field(default_factory=list)
    decision_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not self.prompt_version:
            self.prompt_version = NO_PROMPT_VERSION
        if not self.requirement_ids:
            self.requirement_ids = []

    @classmethod
    def create(cls, ticket_id: str, stage: str, action_taken: str, body: str | None = None,
               **kwargs: Any) -> "DecisionRecord":
        """Build a record whose ``input_summary`` comes from ``body`` with PII removed."""
        pii_kwargs = kwargs.pop("pii_kwargs", {})
        kwargs.setdefault("input_summary", build_input_summary(body, **pii_kwargs))
        return cls(ticket_id=ticket_id, stage=stage, action_taken=action_taken, **kwargs)

    def validate(self) -> None:
        if self.stage not in STAGES:
            raise ValueError(f"invalid stage {self.stage!r}; allowed: {STAGES}")
        if self.action_taken not in ACTIONS:
            raise ValueError(f"invalid action_taken {self.action_taken!r}; allowed: {ACTIONS}")


class DecisionLog:
    """SQLite-backed log. One short-lived connection per operation, so it survives restarts."""

    def __init__(self, db_path: str | Path, retry_delay_s: float = 0.05):
        self.db_path = str(db_path)
        self._retry_delay_s = retry_delay_s
        self._lock = threading.Lock()
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._memory_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._memory_conn = sqlite3.connect(":memory:", check_same_thread=False)
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        if self._memory_conn is not None:
            return self._memory_conn
        return sqlite3.connect(self.db_path, timeout=5.0)

    def _insert(self, record: DecisionRecord) -> None:
        values = []
        for col in _COLUMNS:
            v = getattr(record, col)
            values.append(json.dumps(v, default=str) if col in _JSON_COLUMNS else v)
        conn = self._connect()
        try:
            with self._lock, conn:
                conn.execute(
                    f"INSERT INTO decisions ({', '.join(_COLUMNS)}) VALUES ({', '.join('?' * len(_COLUMNS))})",
                    values,
                )
        finally:
            if conn is not self._memory_conn:
                conn.close()

    def write(self, record: DecisionRecord) -> bool:
        """Write a record, retrying once on ``sqlite3.OperationalError``.

        Returns True on success. If the retry also fails, increments
        ``decision_log_write_failures_total`` and returns False; the caller must then
        escalate the ticket and continue (Requirement 8.6). Invalid stage/action values
        raise ``ValueError`` (a programming error, not a storage failure).
        """
        record.validate()
        for attempt in (1, 2):
            try:
                self._insert(record)
                return True
            except sqlite3.OperationalError as exc:
                logger.warning("decision log write failed (attempt %d): %s", attempt, exc)
                if attempt == 1:
                    time.sleep(self._retry_delay_s)
        _count_write_failure()
        return False

    def read(self, ticket_id: str | None = None) -> list[dict]:
        sql = f"SELECT {', '.join(_COLUMNS)} FROM decisions"
        params: tuple = ()
        if ticket_id is not None:
            sql += " WHERE ticket_id = ?"
            params = (ticket_id,)
        sql += " ORDER BY rowid"
        conn = self._connect()
        try:
            rows = conn.execute(sql, params).fetchall()
        finally:
            if conn is not self._memory_conn:
                conn.close()
        out = []
        for row in rows:
            d = dict(zip(_COLUMNS, row))
            for col in _JSON_COLUMNS:
                d[col] = json.loads(d[col])
            out.append(d)
        return out

    def reconcile(self, ticket_ids: list[str]) -> dict:
        """Check every ticket has a routing record and exactly one final action.

        The final action is the action of the ticket's last routing-stage record, which
        must be ``auto_respond`` or ``escalate`` (a validation ``block`` is followed by a
        routing ``escalate``). Returns ``{"ok", "tickets_checked", "decisions_logged", "gaps"}``.
        """
        gaps: list[dict] = []
        conn = self._connect()
        try:
            for tid in ticket_ids:
                rows = conn.execute(
                    "SELECT action_taken FROM decisions WHERE ticket_id = ? AND stage = 'routing' ORDER BY rowid",
                    (tid,),
                ).fetchall()
                if not rows:
                    gaps.append({"ticket_id": tid, "issue": "missing_routing_record"})
                elif rows[-1][0] not in FINAL_ACTIONS:
                    gaps.append({"ticket_id": tid, "issue": "no_final_action", "last_action": rows[-1][0]})
            total = conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
        finally:
            if conn is not self._memory_conn:
                conn.close()
        return {"ok": not gaps, "tickets_checked": len(ticket_ids), "decisions_logged": total, "gaps": gaps}
