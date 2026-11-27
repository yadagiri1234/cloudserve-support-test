"""Run provenance and append-only run history (Requirements 16.10, 21)."""
from __future__ import annotations

import json
import logging
import os
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_HISTORY_PATH = Path(__file__).resolve().parent / "results" / "run_history.jsonl"


@dataclass
class RunProvenance:
    run_timestamp_utc: str
    system_version: str
    ticket_count: int
    input_file: str  # basename only
    run_mode: str
    output_dir: str

    def to_dict(self) -> dict:
        d = asdict(self)
        d["input_file"] = os.path.basename(str(self.input_file))
        return d


def resolve_system_version(timeout: float = 5.0) -> str:
    """Return `git rev-parse HEAD` output, or "unknown" on any failure."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(Path(__file__).resolve().parent),
        )
        if result.returncode != 0:
            return "unknown"
        out = (result.stdout or "").strip()
        return out or "unknown"
    except Exception:
        return "unknown"


def append_run(history_path, provenance: RunProvenance) -> bool:
    """Append one JSON line. Returns False on write failure; never raises."""
    try:
        path = Path(history_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(provenance.to_dict(), ensure_ascii=False)
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
        return True
    except Exception as exc:  # OSError and serialization errors
        logger.warning("Could not write run history to %s: %s", history_path, exc)
        return False


def count_runs(history_path, input_file) -> int:
    """Count entries whose input_file matches the basename; skip invalid lines."""
    path = Path(history_path)
    if not path.is_file():
        return 0
    name = os.path.basename(str(input_file))
    count = 0
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for raw in fh:
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    obj = json.loads(raw)
                except ValueError:
                    continue
                if isinstance(obj, dict) and obj.get("input_file") == name:
                    count += 1
    except OSError:
        return count
    return count
