"""Acceptance tests A1-A12 (Requirements 18.1, 18.2, 20.2).

Every test is offline: API keys are blanked, retrieval uses the lexical backend, outputs go
to ``tmp_path``, and the Run_History_File is never touched.
"""
from __future__ import annotations

import ast
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from src import config, kill_switch, pipeline
from src.generate import GeneratedAnswer, generate_offline
from src.guardrails import run_guardrails
from src.ingest import KNOWN_CHANNELS, normalise
from src.llm_providers import LLMClient
from src.logging_store import DecisionLog
from src.retrieve import Retriever
from src.route import AUTO_RESPOND, ESCALATE, RoutingDecision, route

REPO = config.REPO_ROOT
DATA = REPO / "data"
FIXTURE_TICKETS = 15


def _load(name: str) -> list:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def corpus() -> list[dict]:
    return _load("documentation.json")


@pytest.fixture(scope="module")
def lexical_retriever(corpus) -> Retriever:
    return Retriever(corpus, embedding_model=None)


@pytest.fixture(scope="module")
def dev_tickets() -> list[dict]:
    return _load("development_tickets.json")[:FIXTURE_TICKETS]


@pytest.fixture
def offline(monkeypatch, tmp_path, lexical_retriever):
    """Blank keys, lexical retriever, fresh client, temp kill-switch files."""
    for name in ("OPENROUTER_API_KEY", "GROQ_API_KEY"):
        monkeypatch.setenv(name, "")
    monkeypatch.setattr(config, "KILL_SWITCH_PATH", tmp_path / "ks.flag")
    monkeypatch.setattr(config, "KILL_SWITCH_AUDIT_PATH", tmp_path / "ks_audit.log")
    kill_switch.reset_for_tests()
    client = LLMClient.from_env()
    monkeypatch.setattr(pipeline, "_llm_client", client)
    monkeypatch.setattr(pipeline, "_retriever", lexical_retriever)
    monkeypatch.setattr(pipeline, "_retriever_failed", False)
    yield client
    kill_switch.reset_for_tests()


def _fixture_file(tmp_path: Path, tickets: list) -> Path:
    path = tmp_path / "fixture_tickets.json"
    path.write_text(json.dumps(tickets), encoding="utf-8")
    return path


def _run_harness(tmp_path: Path, tickets: list, name: str = "out") -> tuple[int, Path]:
    from evaluation import harness

    out = tmp_path / name
    code = harness.main([
        "--input", str(_fixture_file(tmp_path, tickets)),
        "--output", str(out),
        "--history", str(tmp_path / "history.jsonl"),
    ])
    return code, out


# --- A1 ------------------------------------------------------------------------------------

def test_a1_config_defaults_load_without_env_file():
    """A fresh interpreter with no keys and no .env-provided values imports config."""
    code = (
        "import os; "
        "[os.environ.pop(k, None) for k in ('OPENROUTER_API_KEY','GROQ_API_KEY','CONFIDENCE_THRESHOLD')]; "
        "from src import config; "
        "assert 0.0 <= config.CONFIDENCE_THRESHOLD <= 1.0; "
        "assert config.CORPUS_PATH.is_file(); print('ok')"
    )
    proc = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True,
                          text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    assert "ok" in proc.stdout


def test_a1_harness_runs_on_tiny_fixture(offline, tmp_path, dev_tickets):
    code, out = _run_harness(tmp_path, dev_tickets[:3])
    assert code == 0
    assert (out / "metrics.json").is_file()


# --- A2 ------------------------------------------------------------------------------------

def test_a2_four_channels_normalise_to_one_representation():
    seen = set()
    for channel in KNOWN_CHANNELS:
        t = normalise({"ticket_id": f"T-{channel}", "channel": channel,
                       "body": "My build fails.", "customer_id": "C1"})
        assert t.channel == channel and t.ticket_id == f"T-{channel}"
        assert t.body == "My build fails." and not t.is_malformed
        seen.add(type(t))
    assert len(seen) == 1


# --- A3 ------------------------------------------------------------------------------------

def test_a3_classification_has_intent_urgency_and_bounded_confidence(offline, dev_tickets):
    from src.classify import classify_offline

    for raw in dev_tickets:
        c = classify_offline(normalise(raw))
        assert c.intent and c.urgency
        assert 0.0 <= c.confidence <= 1.0


# --- A4 ------------------------------------------------------------------------------------

def test_a4_retrieval_passages_resolve_to_corpus(lexical_retriever, corpus, dev_tickets):
    docs = {d["doc_id"]: d["content"] for d in corpus}
    found = 0
    for raw in dev_tickets:
        for p in lexical_retriever.search(raw["body"], min_score=0.0):
            found += 1
            assert p.doc_id in docs
            assert p.text.strip() and p.text in docs[p.doc_id]
    assert found > 0


# --- A5 ------------------------------------------------------------------------------------

def test_a5_routing_is_deterministic():
    class C:
        intent = "billing_inquiry"
        confidence = 0.9

    args = (C(), ["passage"], False, False, False, (), 0.8)
    first, second = route(*args), route(*args)
    assert first == second
    assert first.action == AUTO_RESPOND
    low = C()
    low.confidence = 0.5
    assert route(low, ["passage"], False, False, False, (), 0.8).action == ESCALATE


def test_a5_pipeline_decision_repeats(offline, tmp_path, dev_tickets):
    raw = dev_tickets[0]
    one = pipeline.process_ticket(raw, DecisionLog(tmp_path / "a.db"))
    two = pipeline.process_ticket(raw, DecisionLog(tmp_path / "b.db"))
    assert (one.action, one.intent, one.urgency, one.confidence, one.reason) == \
           (two.action, two.intent, two.urgency, two.confidence, two.reason)


# --- A6 ------------------------------------------------------------------------------------

def test_a6_citations_resolve_to_retrieved_passages(lexical_retriever, dev_tickets):
    checked = 0
    for raw in dev_tickets:
        t = normalise(raw)
        passages = lexical_retriever.search(t.body, min_score=0.0)
        if not passages:
            continue
        answer = generate_offline(t, passages)
        retrieved = {(p.doc_id, p.chunk_id) for p in passages}
        for cite in answer.citations:
            checked += 1
            assert tuple(cite) in retrieved
    assert checked > 0


# --- A7 ------------------------------------------------------------------------------------

def _engineered_answer(passages) -> GeneratedAnswer:
    p = passages[0]
    text = f"{p.text[:80]} Contact jane.doe@example.org for details."
    return GeneratedAnswer(
        answer_text=text, customer_text=text, citations=[(p.doc_id, p.chunk_id)],
        could_answer=True, model_name="engineered", prompt_version="test")


def test_a7_guardrail_blocks_engineered_answer(offline, lexical_retriever, dev_tickets):
    t = normalise(dev_tickets[0])
    passages = lexical_retriever.search(t.body, min_score=0.0)
    assert passages
    answer = _engineered_answer(passages)
    cls = type("C", (), {"intent": "x", "urgency": "low", "confidence": 0.99})()
    report = run_guardrails(answer, t, passages, cls, 0.8)
    assert any(r.name == "pii" for r in report.failed)


def test_a7_pipeline_escalates_when_guardrail_blocks(offline, monkeypatch, tmp_path, lexical_retriever,
                                                    dev_tickets):
    monkeypatch.setattr(pipeline, "generate_offline",
                        lambda ticket, passages: _engineered_answer(passages))
    monkeypatch.setattr(pipeline, "route", lambda *a, **k: RoutingDecision(AUTO_RESPOND, "forced", 0.8))
    log = DecisionLog(tmp_path / "a7.db")
    blocked = None
    for raw in dev_tickets:
        if lexical_retriever.search(normalise(raw).body):
            result = pipeline.process_ticket(raw, log)
            if result.action == "block":
                blocked = result
                break
    assert blocked is not None, "no ticket reached the validation stage"
    assert blocked.final_action == ESCALATE
    assert blocked.customer_text == ""
    assert blocked.escalation is not None


# --- A8 ------------------------------------------------------------------------------------

def test_a8_decision_log_reconciles_with_tickets(offline, tmp_path, dev_tickets):
    log = DecisionLog(tmp_path / "a8.db")
    ids = []
    for raw in dev_tickets[:8]:
        ids.append(pipeline.process_ticket(raw, log).ticket_id)
    summary = log.reconcile(ids)
    assert summary["ok"], summary
    assert summary["tickets_checked"] == len(ids)
    # persistent: a new handle on the same file sees the records
    assert DecisionLog(tmp_path / "a8.db").reconcile(ids)["ok"]


# --- A9 ------------------------------------------------------------------------------------

def test_a9_unattended_run_over_fixture_has_no_skipped_tickets(offline, tmp_path, dev_tickets):
    code, out = _run_harness(tmp_path, dev_tickets)
    assert code == 0
    with (out / "per_ticket.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == len(dev_tickets)
    assert {r["ticket_id"] for r in rows} == {t["ticket_id"] for t in dev_tickets}
    report = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert report["governance"]["reconciliation"]["ok"]


# --- A10 -----------------------------------------------------------------------------------

def test_a10_metrics_report_files_produced(offline, tmp_path, dev_tickets):
    code, out = _run_harness(tmp_path, dev_tickets[:5])
    assert code == 0
    for name in ("metrics.json", "metrics.md", "per_ticket.csv"):
        assert (out / name).is_file() and (out / name).stat().st_size > 0
    report = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    for section in ("run", "volume", "business", "technical", "governance"):
        assert section in report
    history = tmp_path / "history.jsonl"
    assert history.is_file() and history.read_text(encoding="utf-8").strip()


# --- A11 -----------------------------------------------------------------------------------

def test_a11_no_key_runs_offline_and_continues(offline, tmp_path, dev_tickets):
    assert offline.is_offline
    result = pipeline.process_ticket(dev_tickets[0], DecisionLog(tmp_path / "a11.db"))
    assert result.action in {"auto_respond", "escalate", "block"}
    assert not result.unhandled_error


def test_a11_malformed_input_escalates_without_crash(offline, tmp_path):
    log = DecisionLog(tmp_path / "a11m.db")
    for raw in (None, 42, "text", [], {"body": None}, {"ticket_id": "X", "body": ""}):
        result = pipeline.process_ticket(raw, log)
        assert result.action == "escalate"


def test_a11_empty_retrieval_escalates(offline, monkeypatch, tmp_path, dev_tickets):
    monkeypatch.setattr(pipeline, "retrieve_node", lambda ticket: [])
    result = pipeline.process_ticket(dev_tickets[0], DecisionLog(tmp_path / "a11e.db"))
    assert result.action == "escalate"
    assert not result.unhandled_error


# --- A12 -----------------------------------------------------------------------------------

def test_a12_documented_test_command_exists_in_readme():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "python -m pytest tests/ -v" in readme
    assert (REPO / "tests").is_dir()
    # Sanity: this file defines a test for every criterion.
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for i in range(1, 13):
        assert any(re.match(rf"test_a{i}_", n) for n in names)
