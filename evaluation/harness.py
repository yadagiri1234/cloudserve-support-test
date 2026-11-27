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
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Iterator

# Allow `python evaluation/harness.py` as well as `python -m evaluation.harness`.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.logging_store import DecisionLog  # noqa: E402
from src.pipeline import TicketResult, process_ticket  # noqa: E402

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


def _build_metrics(
    results: list[TicketResult], malformed: int, input_path: Path, output_dir: Path
) -> dict:
    actions = Counter(r.action for r in results)
    processed = len(results)
    latencies = sorted(r.latency_seconds for r in results)
    return {
        "run": {"input_file": input_path.name, "output_dir": str(output_dir)},
        "volume": {
            "tickets_processed": processed,
            "auto_responded": actions.get("auto_respond", 0),
            "escalated": actions.get("escalate", 0),
            "blocked": actions.get("block", 0),
        },
        "malformed_entries": malformed,
        "latency_seconds": {
            "p50": _percentile(latencies, 50),
            "p95": _percentile(latencies, 95),
        },
    }


def _percentile(sorted_values: list[float], pct: float) -> float | None:
    if not sorted_values:
        return None
    index = min(len(sorted_values) - 1, max(0, round(pct / 100 * (len(sorted_values) - 1))))
    return sorted_values[index]


def _render_markdown(metrics: dict) -> str:
    vol = metrics["volume"]
    lat = metrics["latency_seconds"]

    def fmt(v: float | None) -> str:
        return "n/a" if v is None else f"{v:.4f}"

    return "\n".join(
        [
            "# Metrics Report",
            "",
            f"- Input file: {metrics['run']['input_file']}",
            f"- Tickets processed: {vol['tickets_processed']}",
            f"- Auto-responded: {vol['auto_responded']}",
            f"- Escalated: {vol['escalated']}",
            f"- Blocked: {vol['blocked']}",
            f"- Malformed entries: {metrics['malformed_entries']}",
            f"- Latency p50 (s): {fmt(lat['p50'])}",
            f"- Latency p95 (s): {fmt(lat['p95'])}",
            "",
        ]
    )


def run(input_path: Path, output_dir: Path, decision_log_path: Path | None = None) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    # Fresh Decision_Log per run (default: decisions.db in the output directory).
    log_path = decision_log_path or (output_dir / "decisions.db")
    log_path.unlink(missing_ok=True)
    decision_log = DecisionLog(log_path)

    results: list[TicketResult] = []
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
                if result.is_malformed or isinstance(raw, _MalformedLine):
                    malformed += 1
                results.append(result)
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

    metrics = _build_metrics(results, malformed, input_path, output_dir)
    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (output_dir / "metrics.md").write_text(_render_markdown(metrics), encoding="utf-8")
    print(f"processed {len(results)} tickets ({malformed} malformed); report in {output_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evaluation.harness")
    parser.add_argument("--input", required=True, help="path to a ticket file (JSON or JSON Lines)")
    parser.add_argument("--output", required=True, help="output directory (created if missing)")
    parser.add_argument("--decision-log", default=None,
                        help="Decision_Log SQLite path (default: <output>/decisions.db, recreated each run)")
    args = parser.parse_args(argv)
    log_path = Path(args.decision_log) if args.decision_log else None
    return run(Path(args.input), Path(args.output), log_path)


if __name__ == "__main__":
    sys.exit(main())
