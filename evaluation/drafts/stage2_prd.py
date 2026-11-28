"""Stage 2 (PRD v1) draft generator (Requirements 26.2, 26.6, 29.1-29.7).

    python -m evaluation.drafts.stage2_prd [--spec-dir DIR] [--findings FILE]
        [--register FILE] [--traceability FILE] [--output docs/submission]

Writes ``stage_2_prd_v1.md`` through ``write_draft``. Every requirement cites only
Evidence_IDs found in the Findings_File, chosen through the fixed ``EVIDENCE_MAP``
below. A requirement whose mapping matches nothing is marked ``NO_EVIDENCE``. Nothing
is invented: judgement fields stay ``TODO(user)``.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any

from evaluation.drafts.common import cite, todo, write_draft

ROOT = Path(__file__).resolve().parents[2]
SPEC_NAME = "cloudserve-support-triage-system"
FINDINGS_SOURCE = "findings.json"
NO_EVIDENCE = "NO EVIDENCE - user to justify or remove"
PRD_VERSION = "v1"

# Requirement 16.7 targets: key -> (measure, target text).
TARGETS: dict[str, tuple[str, str]] = {
    "fcr": ("First contact resolution", ">= 60%"),
    "mean_response_time": ("Mean response time", "< 5 minutes"),
    "csat_proxy": ("CSAT proxy", ">= 4.0"),
    "escalation_rate": ("Escalation rate", "<= 30%"),
    "precision": ("Classification precision", ">= 85%"),
    "hallucination_rate": ("Hallucination rate", "<= 5%"),
    "citation_accuracy": ("Citation accuracy", ">= 95%"),
    "p95_latency": ("p95 latency", "< 3 seconds"),
    "availability": ("Availability", ">= 99.5%"),
    "pii": ("PII in outbound answers", "zero"),
    "variation": ("Cross-group variation", "< 5 percentage points"),
    "calibration": ("Calibration error", "within 5 percentage points"),
    "log_completeness": ("Decision-log completeness", "100%"),
}
# Success measure -> Findings_File key holding its measured history baseline.
BASELINE_KEYS = {
    "fcr": "baseline.overall.fcr_rate",
    "csat_proxy": "baseline.overall.mean_csat",
    "escalation_rate": "baseline.overall.escalation_rate",
}

# Fixed, documented mapping from requirement topic to Findings_File keys. An entry is a
# key prefix (ending in ".") or an exact key. Requirements not listed have no
# measured discovery evidence and are marked NO EVIDENCE.
EVIDENCE_MAP: dict[str, tuple[str, ...]] = {
    "FR-02": ("channel_share.",),
    "FR-03": ("intent_share.", "urgency_share."),
    "FR-04": ("answerable_from_docs_share", "interview_claim.sofia_known_answers"),
    "FR-05": ("must_not_auto_respond_share", "expected_route_share.",
              "interview_claim.daniel_escalations_answerable"),
    "FR-06": ("answerable_from_docs_share",),
    "FR-13": ("channel_share.",),
    "FR-16": ("baseline.overall.",),
    "FR-19": ("customer_tier_share.", "customer_region_share.", "language_fluency_share.",
              "interview_claim.sofia_non_fluent_csat"),
    "NFR-03": ("answerable_from_docs_share",),
    "NFR-06": ("customer_tier_share.", "customer_region_share.", "language_fluency_share.",
               "interview_claim.sofia_non_fluent_csat"),
}

# Chosen acceptance criteria (1-based) per requirement number; default is criterion 1.
CRITERIA: dict[int, tuple[int, ...]] = {
    3: (6,), 5: (9,), 7: (11, 12), 8: (5,), 12: (3,), 16: (7,),
}

# NFR rows: id, category, statement, spec requirements used for traceability, verification.
NFRS = (
    ("NFR-01", "Latency", "p95 latency under 3 seconds per ticket", (16,),
     "Harness Metrics_Report p95 latency (Requirement 16.3, 16.7)"),
    ("NFR-02", "Availability", "At least 99.5% of tickets reach a final action without an unhandled error",
     (16, 11), "Harness availability figure (Requirement 16.11)"),
    ("NFR-03", "Accuracy", "Classification precision at least 85%, hallucination rate at most 5%, "
     "citation accuracy at least 95%", (3, 7), "Harness Metrics_Report technical and governance figures"),
    ("NFR-04", "Privacy", "Zero PII in released outbound answers", (7,),
     "Harness PII detection count over the development and validation sets (Requirement 7.11)"),
    ("NFR-05", "Auditability", "Decision-log completeness of 100%, every ticket reconciled", (8,),
     "Harness reconciliation result (Requirement 8.5)"),
    ("NFR-06", "Fairness", "Cross-group variation under 5 percentage points for tier, region and "
     "language fluency", (19, 16), "Harness fairness tables (Requirement 16.5)"),
    ("NFR-07", "Cost", "", (9,), ""),
)

OUT_OF_SCOPE_ROWS = 3
ASSUMPTION_ROWS = 3
OPEN_QUESTION_ROWS = 2


def _stat(s: Any, name: str) -> Any:
    return s.get(name) if isinstance(s, dict) else getattr(s, name, None)


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _fmt(v: Any) -> str:
    return ", ".join(f"{k}: {_fmt(x)}" for k, x in sorted(v.items())) if isinstance(v, dict) else str(v)


def evidence_ids(req_id: str, findings: list) -> list[str]:
    """Evidence_IDs from the Findings_File matching the fixed mapping for ``req_id``."""
    pats = EVIDENCE_MAP.get(req_id, ())
    ids = []
    for s in findings:
        key, eid = _stat(s, "key"), _stat(s, "evidence_id")
        if not key or not eid:
            continue
        if any(key == p or (p.endswith(".") and key.startswith(p)) for p in pats):
            ids.append(eid)
    return sorted(set(ids))


def _ev_cell(ids: list[str]) -> str:
    return f"{', '.join(ids)} {cite(FINDINGS_SOURCE, 'Evidence_IDs')}" if ids else NO_EVIDENCE


def parse_spec_requirements(text: str) -> dict[int, dict]:
    """Parse requirements.md into {number: {title, criteria}}."""
    out: dict[int, dict] = {}
    cur = None
    for line in text.splitlines():
        m = re.match(r"###\s+Requirement\s+(\d+):\s*(.+)", line)
        if m:
            cur = out[int(m.group(1))] = {"title": m.group(2).strip(), "criteria": {}}
            continue
        c = re.match(r"(\d+)\.\s+(.*)", line)
        if c and cur is not None:
            cur["criteria"][int(c.group(1))] = c.group(2).strip()
    return out


def parse_register(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[1].startswith("PR-"):
            rows.append({"file": cells[0], "version": cells[1], "purpose": cells[2],
                         "requirement_ids": [r.strip() for r in cells[3].split(",") if r.strip()]})
    return rows


_SYMBOL = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _symbol_file(name: str) -> str:
    """Return the ``src/`` file that defines top-level symbol ``name``, or ''."""
    pat = re.compile(rf"^(?:def |class )?{re.escape(name)}\b", re.M)
    for f in sorted((ROOT / "src").glob("*.py")):
        if pat.search(f.read_text(encoding="utf-8")):
            return f"src/{f.name}"
    return ""


def parse_traceability(text: str) -> dict[int, dict[str, list[str]]]:
    """Map requirement number -> source modules and tests from docs/traceability.md."""
    out: dict[int, dict[str, list[str]]] = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.fullmatch(r"A\d+", cells[0]) and len(cells) == 5:
            reqs, mods, tests = cells[2], cells[3], cells[4]
        elif re.fullmatch(r"FR-\d+", cells[0]) and len(cells) == 5:
            reqs, mods, tests = cells[1], cells[3], cells[4]
        else:
            continue
        for n in re.findall(r"\d+", reqs):
            d = out.setdefault(int(n), {"modules": [], "tests": []})
            for key, val in (("modules", mods), ("tests", tests)):
                for item in re.findall(r"`([^`]+)`", val):
                    if key == "modules" and _SYMBOL.fullmatch(item):
                        item = _symbol_file(item)  # symbols are not modules
                        if not item:
                            continue
                    if item not in d[key]:
                        d[key].append(item)
    return out


def _prompt_ids(num: int, register: list[dict]) -> str:
    ids = sorted({r["version"] for r in register
                  if any(x.split(".")[0] == str(num) for x in r["requirement_ids"])})
    return ", ".join(ids) if ids else "none"


def _trace_cells(nums: tuple[int, ...], trace: dict) -> tuple[str, str]:
    mods: list[str] = []
    tests: list[str] = []
    for n in nums:
        for m in trace.get(n, {}).get("modules", []):
            if m not in mods:
                mods.append(m)
        for t in trace.get(n, {}).get("tests", []):
            if t not in tests:
                tests.append(t)
    return (", ".join(mods) or "none", ", ".join(tests) or "none")


def _acceptance(num: int, spec: dict[int, dict]) -> str:
    crit = spec.get(num, {}).get("criteria", {})
    picks = [f"{num}.{i}: {crit[i]}" for i in CRITERIA.get(num, (1,)) if i in crit]
    return " ".join(picks) if picks else todo("acceptance statement")


def generate_stage2_prd(findings: list, requirements_ids: list[str], targets: dict, *,
                        spec_requirements: dict[int, dict] | None = None,
                        prompt_register: list[dict] | None = None,
                        trace: dict | None = None,
                        notes: list[str] | None = None) -> str:
    """Return the generated-region body with the nine Stage 2 sections.

    ``findings`` holds statistics and interview claims (each with ``evidence_id`` and
    ``key``). ``requirements_ids`` lists the ``FR-nn`` identifiers to render.
    ``targets`` maps measure key to ``(measure, target text)``.
    """
    spec = spec_requirements or {}
    register = prompt_register or []
    trace = trace or {}
    notes = notes or []
    L: list[str] = ["# Stage 2: Product Requirements Document", ""]

    L += ["## 1. Document control", ""]
    L += _table(["Field", "Value"], [
        ["Version", PRD_VERSION], ["Written by", todo("author")], ["Date", todo("document date")],
        ["Status", "Draft for review"], ["Approved by", todo("approver")]])

    L += ["", "## 2. The problem in one paragraph", "",
          todo("problem statement (copy from the Stage 1 problem statement)"), ""]

    L += ["## 3. Who this is for", ""]
    L += _table(["User group", "What they need from this system", "What they currently do instead",
                 "How you will know it worked for them"],
                [[g, todo("needs"), todo("current workaround"), todo("success signal")] for g in (
                    "Customers raising tickets", "Tier one support agents",
                    "Tier two and specialist agents", "The head of support")])

    fr_ids = list(requirements_ids)
    L += ["", "## 4. Functional requirements", ""]
    if not fr_ids:
        L += [todo("functional requirements (no requirement list was available)"), ""]
    rows = []
    for rid in fr_ids:
        num = int(rid.split("-")[1])
        title = spec.get(num, {}).get("title") or todo("requirement statement")
        rows.append([rid, title, todo("priority"), _ev_cell(evidence_ids(rid, findings)),
                     _acceptance(num, spec)])
    if rows:
        L += _table(["ID", "Requirement", "Priority", "Discovery evidence", "Acceptance criteria"], rows)

    L += ["", "## 5. Non-functional requirements", ""]
    nrows = []
    for nid, cat, stmt, _nums, how in NFRS:
        nrows.append([nid, cat, stmt or todo("requirement statement"),
                      _ev_cell(evidence_ids(nid, findings)), how or todo("verification")])
    L += _table(["ID", "Category", "Requirement", "Discovery evidence", "How it will be verified"], nrows)

    L += ["", "## 6. What is deliberately out of scope", ""]
    L += _table(["Not building", "Why not", "What would have to change for this to be reconsidered"],
                [[todo("excluded item"), todo("reason"), todo("reconsideration condition")]
                 for _ in range(OUT_OF_SCOPE_ROWS)])

    L += ["", "## 7. Assumptions and their consequences", ""]
    L += _table(["Assumption", "Why you believe it", "What happens if it is false", "How you will find out"],
                [[todo("assumption"), todo("basis"), todo("consequence"), todo("check")]
                 for _ in range(ASSUMPTION_ROWS)])

    L += ["", "## 8. Success measures", "",
          "Targets come from Requirement 16.7. Baselines are measured history values from the "
          "Findings_File where one exists.", ""]
    by_key = {_stat(s, "key"): s for s in findings}
    srows = []
    for key, (measure, target) in targets.items():
        bkey = BASELINE_KEYS.get(key)
        b = by_key.get(bkey) if bkey else None
        baseline = (f"{_fmt(_stat(b, 'value'))} {cite(FINDINGS_SOURCE, _stat(b, 'evidence_id'))}"
                    if b else todo("baseline"))
        srows.append([measure, baseline, target, "Harness Metrics_Report (Requirement 16)",
                      todo("client-approved wording"), todo("reported by")])
    L += _table(["Measure", "Baseline", "Target", "Measured how", "Client-approved wording", "Reported by"],
                srows)

    L += ["", "## 9. Open questions", ""]
    qrows = [[n, todo("why it matters"), todo("owner"), todo("resolution")] for n in notes]
    noev = [r[0] for r in rows + nrows if r[3] == NO_EVIDENCE]
    if noev:
        qrows.append([f"Requirements without discovery evidence: {', '.join(noev)}",
                      "Each needs a justification or removal", todo("owner"), todo("resolution")])
    qrows += [[todo("question"), todo("why it matters"), todo("owner"), todo("resolution")]
              for _ in range(OPEN_QUESTION_ROWS)]
    L += _table(["Question", "Why it matters", "Owner", "Resolve by"], qrows)

    L += ["", "## Traceability chain", "",
          "One row per requirement identifier. Prompt identifiers come from `prompts/REGISTER.md`; "
          "source modules and tests come from `docs/traceability.md`.", ""]
    trows = []
    for rid in fr_ids:
        num = int(rid.split("-")[1])
        mods, tests = _trace_cells((num,), trace)
        trows.append([rid, _ev_cell(evidence_ids(rid, findings)), _prompt_ids(num, register), mods, tests])
    for nid, _cat, _stmt, nums, _how in NFRS:
        mods, tests = _trace_cells(nums, trace)
        pids = ", ".join(sorted({p for n in nums for p in _prompt_ids(n, register).split(", ")
                                 if p != "none"})) or "none"
        trows.append([nid, _ev_cell(evidence_ids(nid, findings)), pids, mods, tests])
    L += _table(["Requirement", "Evidence_IDs", "Prompt identifier", "Source module", "Test identifier"], trows)
    return "\n".join(L).rstrip("\n") + "\n"


def resolve_spec_dir(arg: str | None) -> Path | None:
    cands = [Path(arg)] if arg else [ROOT / ".kiro" / "specs" / SPEC_NAME,
                                     ROOT.parent / ".kiro" / "specs" / SPEC_NAME]
    return next((c for c in cands if (c / "requirements.md").is_file()), None)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.stage2_prd")
    ap.add_argument("--spec-dir", default=None)
    ap.add_argument("--findings", default=str(ROOT / "docs" / "evidence" / "findings.json"))
    ap.add_argument("--register", default=str(ROOT / "prompts" / "REGISTER.md"))
    ap.add_argument("--traceability", default=str(ROOT / "docs" / "traceability.md"))
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    fpath = Path(args.findings)
    if not fpath.is_file():
        print(f"error: findings file not found: {fpath}. Run evaluation.drafts.stage1 first.",
              file=sys.stderr)
        return 2
    data = json.loads(fpath.read_text(encoding="utf-8"))
    findings = list(data["statistics"]) + list(data.get("interview_claims", []))

    notes: list[str] = []
    spec: dict[int, dict] = {}
    spec_dir = resolve_spec_dir(args.spec_dir)
    if spec_dir is None:
        notes.append(todo("requirements source missing: requirements.md of spec "
                          f"{SPEC_NAME} not found; pass --spec-dir"))
        print("warning: spec requirements not found; writing a TODO note", file=sys.stderr)
    else:
        spec = parse_spec_requirements((spec_dir / "requirements.md").read_text(encoding="utf-8"))
    fr_ids = [f"FR-{n:02d}" for n in sorted(spec) if n <= 25]

    def read(p: str) -> str:
        return Path(p).read_text(encoding="utf-8") if Path(p).is_file() else ""

    body = generate_stage2_prd(findings, fr_ids, TARGETS, spec_requirements=spec,
                               prompt_register=parse_register(read(args.register)),
                               trace=parse_traceability(read(args.traceability)), notes=notes)
    out = Path(args.output) / "stage_2_prd_v1.md"
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ok = write_draft(out, body)
    for x in w:
        print(f"warning: {x.message}", file=sys.stderr)
    print(f"wrote {out}" if ok else f"left {out} untouched")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
