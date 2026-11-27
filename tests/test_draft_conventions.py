"""Documentation_Track draft conventions, checked on every generated and committed draft.

Every draft is generated from small fixture inputs written under ``tmp_path`` so that the test
needs nothing outside the repository (the spec folder is not part of a clean checkout).

Checks, each with negative synthetic cases:
  * the Draft_Banner is the first content of every draft (26.2, 26.8)
  * a User_Judgement_Field holds blank, ``TODO(user): ...`` or Suggestion_Label text (26.3, 26.4)
  * a field reserved for the user (hours, signature, name, date) never holds a concrete value (26.9)
  * no draft holds schedule content, except Run_History_File timestamps (26.7)
  * page ranges, minute ranges, total length and the live-demonstration minimum in the report
    skeleton and the video outline carry the ``Deliverable-format property`` label (35.11, 36.9)

Validates: Requirements 26.2, 26.3, 26.4, 26.7, 26.8, 26.9, 35.11, 36.9
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from evaluation.drafts import (
    effort_log,
    final_checklist,
    governance,
    report_skeleton,
    stage1,
    stage2_prd,
    stage3_prompts,
    stage4_sprint,
    stage5_revision_log,
    video_outline,
)
from evaluation.drafts.common import (
    DRAFT_BANNER,
    SUGGESTION_LABEL,
    contains_schedule_content,
    render_with_banner,
    write_draft,
)

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "docs" / "submission"
RUN_HISTORY = ROOT / "evaluation" / "results" / "run_history.jsonl"
FORMAT_LABEL = "Deliverable-format property"
FORMAT_LABELLED_DRAFTS = ("report_skeleton.md", "video_outline.md")

# --------------------------------------------------------------------------- declared fields
# Columns and Field/Item row labels that hold the user's own judgement.
USER_COLUMNS = {
    "your answer", "your position", "your entry", "verdict", "owner", "priority", "who does it",
    "how long it should take", "what surprised you", "reported by", "client-approved wording",
    "resolve by", "what to say in the report", "why the difference", "revisit when?",
}
USER_ROW_LABELS = {"written by", "approved by", "who carried out the revision",
                   "who reviewed and agreed it", "other commitments", "times you cannot work"}
# Fields reserved for the user: hours, signature, name, date.
RESERVED_RE = re.compile(r"\b(hours?|signature|name|date)\b", re.IGNORECASE)
LABEL_TABLE_HEADS = {"field", "item", "run field"}
LINE_FIELD_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?P<label>Spoken wording|Your own paragraph|"
    r"[A-Za-z ]{0,40}\b(?:hours?|signature|name|date)\b[A-Za-z ]{0,40}):\s*(?P<value>.*)$",
    re.IGNORECASE)

# --------------------------------------------------------------------------- fixtures: inputs
FINDINGS = [
    {"evidence_id": "EV-001", "key": "channel_count.chat", "value": 6, "ticket_count": 6,
     "low_sample": True, "missing_field": None, "claim_text": None, "source_interview": None},
    {"evidence_id": "EV-002", "key": "channel_share.chat", "value": 0.6, "ticket_count": 10,
     "low_sample": False, "missing_field": None, "claim_text": None, "source_interview": None},
    {"evidence_id": "EV-003", "key": "intent_share.billing", "value": 0.3, "ticket_count": 10,
     "low_sample": False, "missing_field": None, "claim_text": None, "source_interview": None},
    {"evidence_id": "EV-004", "key": "answerable_from_docs_share", "value": 0.5, "ticket_count": 10,
     "low_sample": False, "missing_field": None, "claim_text": None, "source_interview": None},
    {"evidence_id": "EV-005", "key": "baseline.overall.fcr_rate", "value": 0.4, "ticket_count": 10,
     "low_sample": False, "missing_field": None, "claim_text": None, "source_interview": None},
    {"evidence_id": "EV-006", "key": "baseline.overall.repeat_contact_rate", "value": 0.2,
     "ticket_count": 10, "low_sample": False, "missing_field": None, "claim_text": None,
     "source_interview": None},
]
CLAIMS = [
    {"evidence_id": "EV-010", "key": "interview_claim.sofia_known_answers", "value": 0.7,
     "ticket_count": 10, "low_sample": False, "missing_field": None,
     "claim_text": "Seven of ten known issues are repeats", "source_interview": "Sofia"},
]
SPEC_REQUIREMENTS = {
    2: {"title": "Ticket ingestion", "criteria": {1: "THE System SHALL ingest tickets."}},
    4: {"title": "Retrieval", "criteria": {1: "THE System SHALL retrieve documents."}},
}
SPEC_TEXT = (
    "### Requirement 2: Ticket ingestion\n\n"
    "1. THE System SHALL ingest tickets.\n"
    "2. WHEN a ticket arrives, THE System SHALL store it.\n"
)
REGISTER_TEXT = (
    "| file | version | purpose | requirement ids |\n"
    "| --- | --- | --- | --- |\n"
    "| prompts/build/classify.md | PR-001 v1.0 | Classify tickets | 2.1 |\n"
)
TASKS_TEXT = """\
- [ ] 1. Foundations
  - [x] 1.1 Implement ingest
    - _Requirements: 2.1_
  - [ ] 1.2 Write tests for ingest
    - _Requirements: 2.2_
- [ ] 2. Documentation track
  - [ ]* 2.1 Write property tests for drafts
    - _Requirements: 4.1_
"""
PRD_TEXT = "| FR-02 | Ticket ingestion | TODO(user): priority |\n| FR-04 | Retrieval |\n"
METRICS_REPORT = {
    "run": {"system_version": "0.1.0", "ticket_count": 10, "input_file": "validation_tickets.json",
            "run_mode": "offline", "providers": {"llm": "none"}, "models": {}, "prompt_versions": {}},
    "business": {"fcr_pct": 61.2},
    "technical": {"latency_p95_s": 1.4},
    "governance": {"pii_detections": 0},
    "targets": {"hallucination_rate_pct": {"target": "<= 5", "achieved": 1.0, "status": "met"}},
}
RUN_TIMESTAMP = "2025-03-04T10:20:30Z"
RUN_HISTORY_ENTRIES = [{"input_file": "hidden_tickets.json", "run_timestamp_utc": RUN_TIMESTAMP}]
ATTRIBUTION_TOOLS = ["Kiro", "Claude"]


# --------------------------------------------------------------------------- checks
def has_banner(text: str) -> bool:
    """True when the Draft_Banner is the first content of the draft."""
    return text.lstrip("\ufeff").startswith(DRAFT_BANNER)


def _cells(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(c and set(c) <= set("-: ") for c in cells)


def _allowed(value: str) -> bool:
    return value == "" or value.startswith("TODO(user)") or value.startswith(SUGGESTION_LABEL)


def field_violations(text: str) -> list[str]:
    """Declared User_Judgement_Fields and user-reserved fields holding a concrete value."""
    problems: list[str] = []
    header: list[str] | None = None
    for line in text.splitlines():
        m = LINE_FIELD_RE.match(line)
        if m and not line.lstrip().startswith("|") and not _allowed(m.group("value").strip()):
            problems.append(f"{m.group('label')!r} holds {m.group('value').strip()!r}")
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = _cells(line)
        if header is None:
            header = cells
            continue
        if _is_separator(cells):
            continue
        for i, cell in enumerate(cells[: len(header)]):
            if _allowed(cell):
                continue
            col = header[i].lower()
            if col in USER_COLUMNS:
                problems.append(f"judgement column {header[i]!r} holds {cell!r}")
            elif RESERVED_RE.search(col):
                problems.append(f"reserved column {header[i]!r} holds {cell!r}")
        if header and header[0].lower() in LABEL_TABLE_HEADS and len(cells) > 1:
            label = cells[0].lower()
            if (label in USER_ROW_LABELS or RESERVED_RE.search(label)) and not _allowed(cells[1]):
                problems.append(f"field {cells[0]!r} holds {cells[1]!r}")
    return problems


def schedule_violations(text: str, run_timestamps=()) -> bool:
    return contains_schedule_content(text, run_timestamps)


_PAGE = re.compile(r"\b\d+(?:\s*(?:to|-|\u2013)\s*\d+)?\s*pages?\b", re.IGNORECASE)
_MINUTE_RANGE = re.compile(
    r"\bminutes?\s+\d+\s*(?:to|-|\u2013)\s*\d+\b|\b\d+\s*(?:to|-|\u2013)\s*\d+\s*minutes?\b", re.IGNORECASE)
_TOTAL_LENGTH = re.compile(r"\b(?:total|overall)\s+(?:video\s+)?length\b", re.IGNORECASE)
_LIVE_MINIMUM = re.compile(r"\bat least\s+\d+\s+minutes?\b", re.IGNORECASE)


def unlabelled_format_figures(text: str) -> list[str]:
    """Lines showing a page range, minute range, total length or live-demo minimum without the label."""
    return [line.strip() for line in text.splitlines()
            if any(p.search(line) for p in (_PAGE, _MINUTE_RANGE, _TOTAL_LENGTH, _LIVE_MINIMUM))
            and FORMAT_LABEL not in line]


# --------------------------------------------------------------------------- generate all drafts
def _write(path: Path, body: str) -> str:
    assert write_draft(path, body)
    return path.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def generated(tmp_path_factory) -> dict[str, str]:
    out = tmp_path_factory.mktemp("submission")
    drafts: dict[str, str] = {}

    drafts["stage_1_discovery.md"] = _write(out / "stage_1_discovery.md",
                                            stage1.generate_stage1(FINDINGS, CLAIMS))
    drafts["stage_2_prd_v1.md"] = _write(out / "stage_2_prd_v1.md", stage2_prd.generate_stage2_prd(
        FINDINGS + CLAIMS, ["FR-02", "FR-04"], stage2_prd.TARGETS, spec_requirements=SPEC_REQUIREMENTS,
        prompt_register=stage2_prd.parse_register(REGISTER_TEXT.replace("prompts/build/classify.md",
                                                                       "classify.md")),
        trace={2: {"modules": ["src/ingest.py"], "tests": ["tests/test_ingest.py"]}},
        notes=[]))
    drafts["stage_3_prompt_library.md"] = _write(
        out / "stage_3_prompt_library.md",
        stage3_prompts.generate_stage3_prompts(
            REGISTER_TEXT, stage3_prompts.parse_requirements(SPEC_TEXT)))
    drafts["stage_4_sprint_plan.md"] = _write(
        out / "stage_4_sprint_plan.md",
        stage4_sprint.generate_stage4_sprint(stage4_sprint.parse_tasks(TASKS_TEXT),
                                             stage3_prompts.parse_requirements(SPEC_TEXT)))
    drafts["stage_5_prd_revision_log.md"] = _write(
        out / "stage_5_prd_revision_log.md",
        stage5_revision_log.generate_stage5_revision_log(
            PRD_TEXT, "", True, history={"FR-02": "PRD draft row edited in 1 commit(s)"}))
    drafts["risk_register.md"] = _write(
        out / "risk_register.md",
        governance.generate_risk_register(governance.build_control_index(ROOT)))
    drafts["fairness_audit.md"] = _write(
        out / "fairness_audit.md", governance.generate_fairness_audit(METRICS_REPORT))
    drafts["incident_procedure.md"] = _write(
        out / "incident_procedure.md", governance.generate_incident_procedure())
    drafts["kill_switch_answers.md"] = _write(
        out / "kill_switch_answers.md", governance.generate_kill_switch_answers())
    drafts["declaration.md"] = _write(out / "declaration.md", governance.generate_declaration())
    drafts["report_skeleton.md"] = _write(
        out / "report_skeleton.md",
        report_skeleton.generate_report_skeleton(
            METRICS_REPORT, {"statistics": FINDINGS, "interview_claims": CLAIMS},
            RUN_HISTORY_ENTRIES, "hidden_tickets.json", ATTRIBUTION_TOOLS))
    drafts["video_outline.md"] = _write(
        out / "video_outline.md", video_outline.generate_video_outline(METRICS_REPORT))
    drafts["final_checklist.md"] = _write(
        out / "final_checklist.md",
        final_checklist.generate_final_checklist(None, {"effort_log.md": 24}))
    assert effort_log.main(["--output", str(out)]) == 0
    drafts["effort_log.md"] = (out / "effort_log.md").read_text(encoding="utf-8")
    return drafts


def _committed_drafts() -> list[Path]:
    return sorted(SUBMISSION.glob("*.md")) if SUBMISSION.is_dir() else []


def _history_timestamps() -> list[str]:
    stamps: list[str] = []
    if RUN_HISTORY.is_file():
        for raw in RUN_HISTORY.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                stamps.append(str(json.loads(raw).get("run_timestamp_utc", "")))
            except (ValueError, AttributeError):
                continue
    return stamps


# --------------------------------------------------------------------------- generated drafts
def test_every_generator_produced_a_draft(generated):
    assert len(generated) == 14


def test_every_generated_draft_starts_with_banner(generated):
    missing = [n for n, t in generated.items() if not has_banner(t)]
    assert not missing, f"drafts without the Draft_Banner first: {missing}"


def test_generated_drafts_hold_only_blank_todo_or_suggestion_values(generated):
    bad = {n: field_violations(t) for n, t in generated.items() if field_violations(t)}
    assert not bad, f"fields with concrete values: {bad}"


def test_generated_drafts_declare_judgement_fields(generated):
    """The field check is not vacuous: user fields are present and use the placeholder."""
    assert "TODO(user)" in generated["effort_log.md"]
    assert SUGGESTION_LABEL in generated["stage_4_sprint_plan.md"]


def test_generated_drafts_have_no_schedule_content(generated):
    bad = [n for n, t in generated.items() if schedule_violations(t, [RUN_TIMESTAMP])]
    assert not bad, f"drafts with schedule content: {bad}"


def test_only_run_history_timestamps_are_exempt(generated):
    text = generated["report_skeleton.md"]
    assert RUN_TIMESTAMP in text
    assert schedule_violations(text, [])
    assert not schedule_violations(text, [RUN_TIMESTAMP])


@pytest.mark.parametrize("name", FORMAT_LABELLED_DRAFTS)
def test_generated_format_figures_are_labelled(generated, name):
    assert FORMAT_LABEL in generated[name]
    assert unlabelled_format_figures(generated[name]) == [], f"{name}: unlabelled format figures"


# --------------------------------------------------------------------------- committed drafts
def test_committed_drafts_exist():
    assert _committed_drafts(), "docs/submission/ holds no committed drafts"


@pytest.mark.parametrize("path", _committed_drafts(), ids=lambda p: p.name)
def test_committed_draft_follows_conventions(path: Path):
    text = path.read_text(encoding="utf-8")
    assert has_banner(text), f"{path.name}: Draft_Banner is not the first content"
    assert field_violations(text) == [], f"{path.name}: {field_violations(text)}"
    assert not schedule_violations(text, _history_timestamps()), f"{path.name}: schedule content"
    if path.name in FORMAT_LABELLED_DRAFTS:
        assert unlabelled_format_figures(text) == [], f"{path.name}: unlabelled format figures"


# --------------------------------------------------------------------------- negative cases
def test_draft_without_banner_is_detected():
    body = "# Effort Log\n\n| Field | Value |\n|---|---|\n| Full name | TODO(user) |\n"
    assert not has_banner(body)
    assert not has_banner(f"# Title\n\n{DRAFT_BANNER}\n")  # banner not first
    assert has_banner(render_with_banner(body))


@pytest.mark.parametrize("table", [
    "| Field | Value |\n|---|---|\n| Hours available per week | 12 |\n",
    "| Date | Task | Hours |\n|---|---|---|\n| TODO(user) | TODO(user) | 3.5 |\n",
    "| Full name | Signature | Date |\n|---|---|---|\n| Jane Doe | TODO(user) | TODO(user) |\n",
    "| Full name | Signature | Date |\n|---|---|---|\n| TODO(user) | J. Doe | TODO(user) |\n",
    "| Field | Value |\n|---|---|\n| Date of revision | 3 May |\n",
    "- Total hours recorded: 40\n",
])
def test_concrete_reserved_value_is_detected(table):
    assert field_violations(table)


@pytest.mark.parametrize("table", [
    "| Question | Your answer |\n|---|---|\n| Why? | Because it works |\n",
    "| Item | Owner |\n|---|---|\n| X | Sam |\n",
    "Spoken wording: Hello everyone\n",
])
def test_concrete_judgement_value_is_detected(table):
    assert field_violations(table)


@pytest.mark.parametrize("table", [
    "| Field | Value |\n|---|---|\n| Hours available per week | TODO(user) |\n",
    "| Question | Your answer |\n|---|---|\n| Why? |  |\n",
    f"| Item | Owner |\n|---|---|\n| X | {SUGGESTION_LABEL}: Sam |\n",
    "Spoken wording: TODO(user): spoken wording\n",
])
def test_blank_todo_and_suggestion_values_pass(table):
    assert field_violations(table) == []


@pytest.mark.parametrize("text", [
    "Finish by the deadline.", "Week 2: build", "Day 3 tasks", "Due 2025-06-01", "3 May", "Milestone one",
])
def test_schedule_content_is_detected(text):
    assert schedule_violations(text)


def test_run_timestamp_is_the_only_exemption():
    text = f"- First run (UTC): {RUN_TIMESTAMP}"
    assert schedule_violations(text)
    assert not schedule_violations(text, [RUN_TIMESTAMP])
    assert schedule_violations(text + " and 2025-04-01", [RUN_TIMESTAMP])


@pytest.mark.parametrize("line", [
    "## 4. The demonstration (minutes 7 to 14)",
    "- total length 20 to 30 pages excluding appendices",
    "## 2. The problem (2 to 3 pages)",
    "- at least 7 minutes of the video show the System running",
    "Overall video length of 20 minutes",
])
def test_unlabelled_format_figure_is_detected(line):
    assert unlabelled_format_figures(line) == [line]
    assert unlabelled_format_figures(f"{line} ({FORMAT_LABEL})") == []


def test_unlabelled_figure_failure_names_the_draft():
    name = "video_outline.md"
    text = render_with_banner("## 4. The demonstration (minutes 7 to 14)\n")
    with pytest.raises(AssertionError, match="video_outline.md"):
        assert unlabelled_format_figures(text) == [], f"{name}: unlabelled format figures"
