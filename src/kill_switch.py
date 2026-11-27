"""Kill switch (Requirement 12).

Two activation surfaces feed one effective state:

* a file flag at ``KILL_SWITCH_PATH``: the switch is active while the file exists;
* an in-memory flag set through :func:`set_active` (used by ``POST /admin/kill-switch``).

The file is checked with a ``stat`` call on every :func:`is_active` call, so a change
applies to the next ticket (well within 5 seconds) with no restart. Each change of the
effective state appends one audit line (timestamp, actor) to ``KILL_SWITCH_AUDIT_PATH``
and updates the ``kill_switch_active`` gauge. No entry is written when the state does
not change.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

from src import config

logger = logging.getLogger(__name__)

ACTOR_FILE = "file"
ACTOR_API_PREFIX = "api"

_lock = threading.RLock()
_api_flag: bool = False
_file_flag: bool = False
_effective: bool | None = None  # None until first evaluation
_last_file_sig: tuple[bool, int] | None = None


def _gauge_set(value: int) -> None:
    """Update the Prometheus gauge; no-op when src.metrics or the gauge is absent."""
    try:
        from src.metrics import KILL_SWITCH_ACTIVE  # type: ignore[attr-defined]

        KILL_SWITCH_ACTIVE.set(value)
    except Exception:  # noqa: BLE001 - metrics must never break the kill switch
        pass


def _write_audit(active: bool, actor: str) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "active": active,
        "event": "activated" if active else "deactivated",
    }
    try:
        path: Path = config.KILL_SWITCH_AUDIT_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    except OSError:
        logger.exception("kill switch audit write failed")


def _file_signature() -> tuple[bool, int]:
    try:
        return True, os.stat(config.KILL_SWITCH_PATH).st_mtime_ns
    except OSError:
        return False, 0


def _refresh(actor: str) -> bool:
    """Recompute the effective state; audit and update the gauge on a change."""
    global _effective, _file_flag, _last_file_sig
    sig = _file_signature()
    _last_file_sig = sig
    _file_flag = sig[0]
    new_state = _file_flag or _api_flag
    if _effective is None:
        # First evaluation: record the starting state. Audit only if it is active.
        _effective = new_state
        _gauge_set(int(new_state))
        if new_state:
            _write_audit(True, actor)
        return new_state
    if new_state != _effective:
        _effective = new_state
        _gauge_set(int(new_state))
        _write_audit(new_state, actor)
    return new_state


def is_active() -> bool:
    """Return the current kill-switch state, re-reading the file flag."""
    with _lock:
        return _refresh(ACTOR_FILE)


def set_active(active: bool, actor: str = "unknown") -> bool:
    """Set the in-memory (API) flag. Returns the resulting effective state."""
    global _api_flag
    with _lock:
        _refresh(ACTOR_FILE)  # attribute any pending file change to the file first
        _api_flag = bool(active)
        return _refresh(f"{ACTOR_API_PREFIX}:{actor}")


def read_audit() -> list[dict]:
    """Return all audit entries, oldest first."""
    path = config.KILL_SWITCH_AUDIT_PATH
    if not path.is_file():
        return []
    entries = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries


def reset_for_tests() -> None:
    """Clear in-memory state (does not touch files)."""
    global _api_flag, _file_flag, _effective, _last_file_sig
    with _lock:
        _api_flag = False
        _file_flag = False
        _effective = None
        _last_file_sig = None
