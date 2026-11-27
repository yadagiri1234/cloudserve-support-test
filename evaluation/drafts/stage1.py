"""Stage 1 (Discovery) draft generator (Requirements 26, 28).

    python -m evaluation.drafts.stage1 [--input data/development_tickets.json] [--output docs/submission]

Runs the discovery analysis on development data only, writes the Findings_File to
``docs/evidence/``, and writes ``stage_1_discovery.md`` through ``write_marked_region``.
Interpretation fields stay ``TODO(user)``. Nothing is invented beyond the measured data.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path
from typing import Any, Iterable

from evaluation import discovery_analysis as da
from evaluation.drafts.common import (
    cite,
    suggestion,
    todo,
    write_draft,
)

FINDINGS_SOURCE = "findings.json"
ROOT = Path(__file__).resolve().parents[2]
PEOPLE = (
    "Marcus Adeyemi, Head of Support",
    "Sofia Restrepo, Tier One Agent",
    "Daniel Okonkwo, Tier Two Engineer",
    "Ines Varga, Technical Writer",
    "Ravi Menon, Customer",
)
RISKS = (
    "The system answers confidently and incorrectly",
    "Private information appears in a reply",
    "Some customers get consistently worse answers",
    "The documentation the system relies on goes out of date",
)
DATA_SOURCES = ("Support tickets", "Documentation", "Past resolutions", "Customer records")


def _stat_get(s: Any, name: str) -> Any:
    return s[name] if isinstance(s, dict) else getattr(s, name)


def _norm(items: Iterable[Any]) -> list[dict]:
    keys = ("evidence_id", "key", "value", "ticket_count", "low_sample", "missing_field",
            "claim_text", "source_interview")
    out = []
    for s in items:
        d = {}
        for k in keys:
            try:
                d[k] = _stat_get(s, k)
            except (AttributeError, KeyError):
                d[k] = None
        out.append(d)
    return sorted(out, key=lambda d: d["key"])


def _fmt(v: Any) -> str:
    if isinstance(v, dict):
        return ", ".join(f"{k}: {_fmt(x)}" for k, x in sorted(v.items()))
    return str(v)


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return lines


def _stat_row(s: dict) -> list[Any]:
    count = "" if s["ticket_count"] is None else f"n={s['ticket_count']}"
    note = " low sample" if s["low_sample"] else ""
    return [s["key"], f"{_fmt(s['value'])} {count}{note}".strip(),
            cite(FINDINGS_SOURCE, s["evidence_id"]), s["evidence_id"], todo("what surprised you")]


def _by_prefix(stats: list[dict], *prefixes: str) -> list[dict]:
    return [s for s in stats if s["key"].startswith(prefixes)]


def generate_stage1(findings: list, claims_tested: list) -> str:
    """Return the generated-region body with the six Stage 1 workbook sections."""
    stats = _norm(findings)
    claims = _norm(claims_tested)
    L: list[str] = ["# Stage 1: Discovery", ""]

    # Section 1
    L += ["## 1. What the interviews tell you", "",
          "The interview transcripts are your own evidence. They are referenced by name only.", ""]
    L += _table(["Who", "What they told you", "What they appear not to know", "What you want to verify in the data"],
                [[p, todo("what they told you"), todo("what they appear not to know"),
                  todo("what to verify")] for p in PEOPLE])
    L += ["", "### Interview claims tested against the development data", "",
          "Measured values only. The verdict is yours to write.", ""]
    L += _table(["Claim", "Source interview", "Measured value", "Tickets", "Evidence_ID", "Verdict"],
                [[c["claim_text"], c["source_interview"], _fmt(c["value"]),
                  "" if c["ticket_count"] is None else c["ticket_count"], c["evidence_id"],
                  todo("verdict")] for c in claims])
    L += ["", "### Where the accounts disagree", ""]
    L += _table(["The disagreement", "Who says what", "How the data settles it", "What follows from the answer"],
                [[todo("disagreement"), todo("who says what"), todo("how the data settles it"),
                  todo("what follows")] for _ in range(3)])
    L += ["", "### What nobody said", ""]
    L += _table(["What was never mentioned", "Why you would have expected it", "How you will check it"],
                [[todo("what was never mentioned"), todo("why expected"), todo("how to check")]])

    # Section 2
    L += ["", "## 2. What the ticket data shows", ""]
    totals = [s for s in stats if s["key"].startswith("channel_count.")]
    total_n = sum(s["value"] for s in totals if isinstance(s["value"], int))
    L += [f"Tickets in the development sample: {total_n} (derived from the channel counts below).", ""]
    groups = (
        ("Split by channel", ("channel_",)),
        ("Split by intent category", ("intent_",)),
        ("Split by urgency", ("urgency_",)),
        ("Outcome shares", ("answerable_from_docs", "must_not_auto_respond", "expected_route")),
        ("Customer tier, region and language fluency",
         ("customer_tier_", "customer_region_", "language_fluency_")),
        ("History baseline (overall and by segment)", ("baseline.",)),
    )
    header = ["What to measure", "Your figure", "Where the figure came from", "Evidence_ID", "What surprised you"]
    for title, prefixes in groups:
        rows = _by_prefix(stats, *prefixes)
        if not rows:
            continue
        L += [f"### {title}", ""] + _table(header, [_stat_row(s) for s in rows]) + [""]

    # Section 3
    L += ["## 3. Where the time actually goes", ""]
    vol = [s for s in stats if s["key"].startswith("intent_share.")]
    L += _table(["Ticket category", "Share of volume", "Estimated share of effort", "Why the two differ",
                 "Evidence for your estimate", "Evidence_ID"],
                [[s["key"].split(".", 1)[1], _fmt(s["value"]), todo("effort share"), todo("why they differ"),
                  todo("evidence"), s["evidence_id"]] for s in vol])
    L += ["", "### Steps an agent takes on a typical ticket", ""]
    L += _table(["Step", "What the agent does", "Roughly how long", "Could this be automated?"],
                [[i, todo("what the agent does"), todo("how long"), todo("automation and why")]
                 for i in range(1, 6)])

    # Section 4
    L += ["", "## 4. What the client counts as success", ""]
    L += _table(["Measure", "Who watches it", "Current value", "What they would call success",
                 "How confident are you", "Evidence_ID"],
                [[s["key"].replace("baseline.overall.", ""), todo("who watches it"),
                  f"{_fmt(s['value'])} {cite(FINDINGS_SOURCE, s['evidence_id'])}", todo("success"),
                  todo("confidence"), s["evidence_id"]] for s in _by_prefix(stats, "baseline.overall.")])
    L += ["", "### The sentence test", ""]
    L += _table(["Prompt", "Your answer"],
                [["This project will have been worth doing if, within three months of launch, ...", todo("answer")],
                 ["We will know it did not work if we see ...", todo("answer")],
                 ["The measure the client will actually be judged on internally is ...", todo("answer")]])

    # Section 5
    gaps = [s for s in stats + claims if s["missing_field"]]
    gap_fields = sorted({s["missing_field"] for s in gaps})
    L += ["", "## 5. Data, constraints and risk", ""]
    L += _table(["Data source", "What it contains", "Quality and gaps", "Access constraints", "Private data present?"],
                [[d, todo("contents"),
                  (f"Fields absent from every development ticket: {', '.join(gap_fields) or 'none'}. "
                   + todo("quality notes")) if d == "Support tickets" else todo("quality and gaps"),
                  todo("access constraints"), todo("private data")] for d in DATA_SOURCES])
    L += ["", "### Initial risk register", ""]
    L += _table(["What could go wrong", "How likely", "How bad", "Who it affects", "First thought on preventing it"],
                [[r, todo("likelihood"), todo("severity"), todo("who"), todo("prevention")] for r in RISKS])

    # Section 6
    def ev(key: str) -> dict | None:
        return next((s for s in stats + claims if s["key"] == key), None)

    parts = []
    for key, label in (("answerable_from_docs_share", "share of tickets answerable from documentation"),
                       ("baseline.overall.repeat_contact_rate", "repeat-contact rate"),
                       ("baseline.overall.fcr_rate", "first-contact resolution rate")):
        s = ev(key)
        if s and s["value"] != da.NOT_AVAILABLE and s["value"] is not None:
            parts.append(f"the {label} is {_fmt(s['value'])} ({s['evidence_id']})")
    stmt = ("In the development sample, " + "; ".join(parts) + "." if parts
            else "The development data holds no figures to support a statement yet.")
    L += ["", "## 6. The problem statement", ""]
    L += _table(["Element", "Your statement", "Which section and row supports it"],
                [[e, todo("statement"), todo("supporting row")] for e in (
                    "What the client asked for",
                    "What the evidence suggests they actually need",
                    "The gap between those two",
                    "Who is affected and how",
                    "What will change if this is solved",
                    "What is explicitly not in scope")])
    L += ["", "### The one paragraph version", "",
          f"{suggestion(stmt)}", "",
          "User must confirm or rewrite this statement", "",
          f"Your own paragraph: {todo('problem statement')}", ""]

    # Open questions
    L += ["## Open questions", ""]
    q: list[str] = []
    for c in claims:
        if c["missing_field"]:
            q.append(f"- Claim {c['evidence_id']} cannot be tested: no `{c['missing_field']}` field in the data.")
    for s in stats:
        if s["low_sample"]:
            q.append(f"- {s['evidence_id']} ({s['key']}) rests on {s['ticket_count']} tickets (low sample).")
    for s in stats:
        if s["value"] == da.NOT_AVAILABLE:
            q.append(f"- {s['evidence_id']} ({s['key']}) is not available: field `{s['missing_field']}` is absent.")
    for c in claims:
        if c["low_sample"]:
            q.append(f"- Claim {c['evidence_id']} rests on {c['ticket_count']} tickets (low sample).")
    L += q or ["- None found in the measured data."]
    return "\n".join(L).rstrip("\n") + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evaluation.drafts.stage1")
    ap.add_argument("--input", default=str(ROOT / "data" / "development_tickets.json"))
    ap.add_argument("--output", default=str(ROOT / "docs" / "submission"))
    ap.add_argument("--evidence-dir", default=str(ROOT / "docs" / "evidence"))
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    if da.is_forbidden_input(args.input):
        print(f"error: refusing {Path(args.input).name}: {da.REFUSAL_MESSAGE}.", file=sys.stderr)
        return 2
    rc = da.main(["--input", args.input, "--output", args.evidence_dir])
    if rc != 0:
        return rc
    import json
    data = json.loads((Path(args.evidence_dir) / "findings.json").read_text(encoding="utf-8"))
    body = generate_stage1(data["statistics"], data["interview_claims"])
    out = Path(args.output) / "stage_1_discovery.md"
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ok = write_draft(out, body)
    for x in w:
        print(f"warning: {x.message}", file=sys.stderr)
    print(f"wrote {out}" if ok else f"left {out} untouched")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
