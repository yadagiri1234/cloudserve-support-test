"""Evaluation harness.

Usage: ``python -m evaluation.harness --input <path> --output <dir>``

Reads a ticket file (JSON array, or JSON Lines as a fallback), processes tickets one at
a time through ``src.pipeline.process_ticket`` and writes ``per_ticket.csv``,
``metrics.json`` and ``metrics.md`` to the output directory. No file names are fixed.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

# Allow `python evaluation/harness.py` as well as `python -m evaluation.harness`.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.logging_store import DecisionLog  # noqa: E402
from evaluation.metrics_calc import compute_metrics  # noqa: E402
from evaluation.report import build_fairness, compare_targets, render_markdown  # noqa: E402
from evaluation.run_history import (  # noqa: E402
    DEFAULT_HISTORY_PATH, RunProvenance, append_run, count_runs, resolve_system_version)
from src.pii import detect_pii  # noqa: E402
from src.pipeline import TicketResult, get_llm_client, process_ticket  # noqa: E402
from src.prompts import validate_prompts  # noqa: E402

logger = logging.getLogger(__name__)

CSV_COLUMNS = ["ticket_id", "action", "intent", "urgency", "confidence", "cited_doc_ids", "latency"]


class InputParseError(Exception):
    """The input file is neither a JSON document nor JSON Lines."""


def iter_tickets(path: Path) -> Iterator[Any]:
    """Yield raw ticket entries. Try a whole-file JSON array first, then JSON Lines.

    Raises InputParseError (before or after yielding for JSON Lines) when neither
    format yields a parseable document.
    """
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        raise InputParseError(f"cannot read input file: {exc}") from exc

    if not text.strip():
        return

    try:
        document = json.loads(text)
        json_error: Exception | None = None
    except json.JSONDecodeError as exc:
        document = None
        json_error = exc

    if json_error is None:
        if isinstance(document, list):
            yield from document
        elif isinstance(document, dict) and isinstance(document.get("tickets"), list):
            yield from document["tickets"]
        else:
            yield document  # a single record
        return

    # JSON Lines fallback.
    parsed_any = False
    first_line_error: str | None = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError as exc:
            if first_line_error is None:
                first_line_error = f"line {line_no}: {exc.msg}"
            yield _MalformedLine(line_no)
            continue
        parsed_any = True
        yield entry
    if not parsed_any:
        raise InputParseError(
            f"input is not valid JSON ({json_error}) and not valid JSON Lines ({first_line_error})"
        )


class _MalformedLine:
    """Marker for an unparseable JSON Lines entry (counted as malformed)."""

    def __init__(self, line_no: int) -> None:
        self.line_no = line_no


def _safe_process(raw: Any, decision_log: DecisionLog | None = None) -> TicketResult:
    start = time.perf_counter()
    try:
        result = process_ticket(None if isinstance(raw, _MalformedLine) else raw, decision_log)
    except Exception as exc:  # defensive: the pipeline should never raise
        ticket_id = raw.get("ticket_id") if isinstance(raw, dict) else None
        result = TicketResult(
            ticket_id=str(ticket_id) if ticket_id else f"ERR-{time.time_ns()}",
            action="escalate",
            intent="unclear_request",
            urgency="low",
            confidence=0.0,
            reason=f"unhandled error: {type(exc).__name__}",
            unhandled_error=True,
        )
    result.latency_seconds = time.perf_counter() - start
    return result


def _unlink_db(path: Path) -> None:
    """Remove a previous Decision_Log (and SQLite side files) so each run starts empty."""
    for suffix in ("", "-wal", "-shm", "-journal"):
        Path(str(path) + suffix).unlink(missing_ok=True)


def _trim_ticket(raw: Any) -> dict:
    """Keep only the fields the metric modules need from a raw ticket (bounded memory)."""
    if not isinstance(raw, dict):
        return {}
    labels = raw.get("labels")
    history = raw.get("history")
    trimmed: dict[str, Any] = {}
    if isinstance(labels, dict) and labels:
        trimmed["labels"] = labels
    if isinstance(history, dict) and history.get("csat_rating") is not None:
        trimmed["history"] = {"csat_rating": history.get("csat_rating")}
    return trimmed


def _segment(raw: Any, key: str, default: str) -> str:
    value = raw.get(key) if isinstance(raw, dict) else None
    return str(value) if value not in (None, "") else default


def _outbound_pii(raw: Any, result: TicketResult) -> int:
    """Count PII spans in a released answer (the author's own identifiers are excluded)."""
    if not result.customer_text:
        return 0
    author = raw if isinstance(raw, dict) else {}
    try:
        return len(detect_pii(
            result.customer_text,
            author_name=author.get("customer_name"),
            author_customer_id=author.get("customer_id"),
            author_email=author.get("customer_email"),
        ))
    except Exception:  # noqa: BLE001 - the report must still be produced
        return 0


def _build_row(raw: Any, result: TicketResult, expected_doc_ids: list) -> dict:
    return {
        "ticket_id": result.ticket_id,
        "action": result.action,
        "final_action": result.final_action,
        "intent": result.intent,
        "urgency": result.urgency,
        "confidence": result.confidence,
        "cited_doc_ids": list(result.cited_doc_ids),
        "retrieved_doc_ids": list(result.cited_doc_ids),
        "latency": result.latency_seconds,
        "unhandled_error": result.unhandled_error,
        "is_malformed": result.is_malformed,
        "citations": [list(c) for c in result.citations],
        "guardrail_results": result.guardrail_results,
        "customer_tier": _segment(raw, "customer_tier", "standard"),
        "customer_region": _segment(raw, "customer_region", "unknown"),
        "language_fluency": _segment(raw, "language_fluency", "unknown"),
        "expected_doc_ids": expected_doc_ids,
    }


class _LogSummary:
    """Adapter giving compute_metrics the log's row count and reconciliation without
    loading every record into memory."""

    def __init__(self, log: DecisionLog) -> None:
        self._log = log
        self._count: int | None = None

    def reconcile(self, ticket_ids: list[str]) -> dict:
        result = self._log.reconcile(ticket_ids)
        self._count = int(result.get("decisions_logged", 0))
        return result

    def read(self) -> range:
        if self._count is None:
            self._count = len(self._log.read())
        return range(self._count)


def _provider_info() -> dict:
    client = get_llm_client()
    try:
        prompts = validate_prompts()
    except Exception:  # noqa: BLE001
        prompts = {}
    return {
        "run_mode": "offline" if client.is_offline else "online",
        "providers": {"primary": client.provider, "fallback": client.fallback_provider},
        "models": {client.provider: client.model_for(client.provider),
                   client.fallback_provider: client.model_for(client.fallback_provider)},
        "prompt_versions": prompts,
    }


def _write_reports(output_dir: Path, report: dict) -> None:
    (output_dir / "metrics.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8")
    (output_dir / "metrics.md").write_text(render_markdown(report), encoding="utf-8")


def run(input_path: Path, output_dir: Path, decision_log_path: Path | None = None,
        history_path: Path | None = None) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    # Fresh Decision_Log per run (default: decisions.db in the output directory), so a reused
    # output directory never double-counts decisions.
    log_path = decision_log_path or (output_dir / "decisions.db")
    _unlink_db(log_path)
    decision_log = DecisionLog(log_path)

    rows: list[dict] = []
    tickets_by_id: dict[str, dict] = {}
    outbound_pii = 0
    malformed = 0
    csv_path = output_dir / "per_ticket.csv"
    try:
        with csv_path.open("w", newline="", encoding="utf-8") as handle, \
                (output_dir / "answers.jsonl").open("w", encoding="utf-8") as answers_handle:
            writer = csv.writer(handle)
            writer.writerow(CSV_COLUMNS)
            for raw in iter_tickets(input_path):
                result = _safe_process(raw, decision_log)
                if result.customer_text:
                    answers_handle.write(json.dumps(
                        {"ticket_id": result.ticket_id, "customer_text": result.customer_text,
                         "citations": [list(c) for c in result.citations]}) + "\n")
                    outbound_pii += _outbound_pii(raw, result)
                if result.is_malformed or isinstance(raw, _MalformedLine):
                    malformed += 1
                trimmed = _trim_ticket(raw)
                if trimmed:
                    tickets_by_id[result.ticket_id] = trimmed
                expected = (trimmed.get("labels") or {}).get("expected_doc_ids") or []
                rows.append(_build_row(raw, result, list(expected)))
                writer.writerow(
                    [
                        result.ticket_id,
                        result.action,
                        result.intent,
                        result.urgency,
                        "" if result.confidence is None else result.confidence,
                        ";".join(result.cited_doc_ids),
                        f"{result.latency_seconds:.6f}",
                    ]
                )
    except InputParseError as exc:
        csv_path.unlink(missing_ok=True)
        print(f"error: parse error: {exc}", file=sys.stderr)
        return 2

    metrics = compute_metrics(rows, tickets_by_id, _LogSummary(decision_log))
    metrics["volume"]["malformed_entries"] = max(metrics["volume"].get("malformed_entries", 0), malformed)
    governance = metrics["governance"]
    governance["pii_in_outbound_answers"] = outbound_pii
    governance["notes"]["pii_in_outbound_answers"] = (
        "PII spans found in answers actually released to customers (author identifiers excluded).")

    rec = governance.get("reconciliation")
    if isinstance(rec, dict) and rows:
        covered = len(rows) - len(rec.get("gaps", []))
        governance["log_completeness_pct"] = round(100.0 * covered / len(rows), 2)
        governance["notes"]["log_completeness_pct"] = (
            "Share of tickets with a routing record and a final action in the Decision_Log.")

    info = _provider_info()
    provenance = RunProvenance(
        run_timestamp_utc=datetime.now(timezone.utc).isoformat(),
        system_version=resolve_system_version(),
        ticket_count=len(rows),
        input_file=input_path.name,
        run_mode=info["run_mode"],
        output_dir=str(output_dir),
    )
    run_block = provenance.to_dict()
    run_block.update({
        "providers": info["providers"],
        "models": info["models"],
        "prompt_versions": info["prompt_versions"],
        "malformed_entries": metrics["volume"]["malformed_entries"],
        "history_write_failed": False,
    })

    fairness = build_fairness(rows)
    report = {
        "run": run_block,
        "volume": metrics["volume"],
        "business": metrics["business"],
        "technical": metrics["technical"],
        "governance": governance,
        "fairness": fairness,
        "targets": compare_targets(metrics, fairness),
    }
    _write_reports(output_dir, report)

    # Append to the Run_History_File only after the report files exist (Requirement 21.1).
    history = history_path or DEFAULT_HISTORY_PATH
    try:
        if not append_run(history, provenance):
            raise OSError("append to run history failed")
    except OSError as exc:
        logger.warning("run history not updated (%s): %s", history, exc)
        run_block["history_write_failed"] = True
        run_block["history_write_error"] = str(exc)
        _write_reports(output_dir, report)

    reconciliation = governance.get("reconciliation")
    recon_ok = isinstance(reconciliation, dict) and reconciliation.get("ok")
    print(f"processed {len(rows)} tickets ({malformed} malformed); "
          f"reconciliation {'ok' if recon_ok else 'FAILED'}; report in {output_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evaluation.harness")
    parser.add_argument("--input", required=True, help="path to a ticket file (JSON or JSON Lines)")
    parser.add_argument("--output", default=None, help="output directory (created if missing)")
    parser.add_argument("--decision-log", default=None,
                        help="Decision_Log SQLite path (default: <output>/decisions.db, recreated each run)")
    parser.add_argument("--history", default=None,
                        help="Run_History_File path (default: evaluation/results/run_history.jsonl)")
    parser.add_argument("--run-count", action="store_true",
                        help="print the number of history entries for the input file name and exit")
    args = parser.parse_args(argv)
    history = Path(args.history) if args.history else DEFAULT_HISTORY_PATH
    if args.run_count:
        print(count_runs(history, args.input))
        return 0
    if not args.output:
        parser.error("--output is required unless --run-count is given")
    log_path = Path(args.decision_log) if args.decision_log else None
    return run(Path(args.input), Path(args.output), log_path, history)


if __name__ == "__main__":
    sys.exit(main())
