# Traceability

This document links each acceptance criterion A1 to A12 of `02_Build_Specification.docx` to the requirements that satisfy it, the source modules that implement it, and the tests that verify it. It also defines the requirement identifier convention used in code.

## 1. Requirement identifier convention (`FR-nn`)

- `FR-nn` identifies the stage behaviour defined by Requirement `nn` of the spec, with `nn` the requirement number (for example `FR-03` is Requirement 3, intent and urgency classification, and `FR-25` is Requirement 25, customer disclosure).
- The `requirement_ids` field of a Decision_Record holds criterion-level identifiers written as `<requirement>.<criterion>`, for example `3.7`. The identifier `3.7` means criterion 7 of `FR-03`. The short form is what the code stores, and the prefix `FR-` and zero padding are implied.
- Every `<requirement>.<criterion>` string used in `src/`, `evaluation/` or `scripts/` appears in section 3 below. Task 13.4 checks this with `tests/test_traceability.py`.
- Requirements 21 to 25 use the same convention: `FR-21` run provenance, `FR-22` repository hygiene, `FR-23` attribution, `FR-24` newcomer README, `FR-25` customer disclosure.

## 2. Acceptance criteria A1 to A12

Test names refer to `tests/test_acceptance.py` (created by task 13.4). Each `test_aN_*` stands for the test function or functions whose name starts with `test_aN_`.

| ID | Acceptance criterion | Requirements | Source modules | Tests |
|---|---|---|---|---|
| A1 | Clean checkout run from the README | 1, 24 | `README.md`, `requirements.txt`, `src/config.py`, `src/logging_store.py`, `evaluation/harness.py`, `.github/workflows/ci.yml` | `tests/test_acceptance.py::test_a1_*` |
| A2 | Four-channel ingestion into one representation | 2 | `src/ingest.py` | `tests/test_acceptance.py::test_a2_*` |
| A3 | Intent and urgency with a Confidence between 0 and 1 | 3 | `src/classify.py`, `src/calibration.py`, `evaluation/calibrate.py`, `config/offline_classifier.json`, `config/routing_config.json` | `tests/test_acceptance.py::test_a3_*` |
| A4 | Retrieval returning Passages that resolve to the Corpus | 4 | `src/retrieve.py` | `tests/test_acceptance.py::test_a4_*` |
| A5 | Threshold routing with a repeatable decision | 5 | `src/route.py`, `src/config.py`, `config/routing_config.json`, `evaluation/calibrate.py` | `tests/test_acceptance.py::test_a5_*` |
| A6 | Citations that resolve to retrieved Passages | 6 | `src/generate.py`, `src/prompts.py`, `prompts/build/PR-03_generate.md` | `tests/test_acceptance.py::test_a6_*` |
| A7 | At least one Guardrail that blocks | 7, 25 | `src/guardrails.py`, `src/pii.py`, `src/pipeline.py` | `tests/test_acceptance.py::test_a7_*` |
| A8 | Persistent Decision_Log that reconciles with tickets processed | 8 | `src/logging_store.py`, `src/pipeline.py`, `evaluation/harness.py` | `tests/test_acceptance.py::test_a8_*` |
| A9 | Full evaluation set in one unattended run, including an unseen file | 1, 11, 15 | `evaluation/harness.py`, `src/pipeline.py`, `src/ingest.py` | `tests/test_acceptance.py::test_a9_*` |
| A10 | Metrics_Report produced without manual work | 15, 16 | `evaluation/harness.py`, `evaluation/metrics_calc.py`, `evaluation/report.py`, `evaluation/run_history.py` | `tests/test_acceptance.py::test_a10_*` |
| A11 | No crash on missing retrieval hit, provider timeout, outage, rate limiting or malformed input | 9, 10, 11, 12 | `src/llm_providers.py`, `src/classify.py`, `src/retrieve.py`, `src/kill_switch.py`, `src/pipeline.py`, `src/ingest.py` | `tests/test_acceptance.py::test_a11_*` |
| A12 | Single documented test command that passes | 18 | `tests/`, `.github/workflows/ci.yml`, `scripts/repo_scan.py`, `README.md` | `tests/test_acceptance.py::test_a12_*` |

The one-row-per-requirement coverage table for Requirements 1 to 38 is added by task 25.6.

## 3. Requirement identifiers used in code

Each row lists an identifier stored in `requirement_ids` by the module shown. The criterion text is a short paraphrase of the spec.

| Identifier | FR | Criterion | Used in |
|---|---|---|---|
| `3.1` | FR-03 | Intent, urgency and Confidence returned | `src/pipeline.py` (classify node) |
| `3.7` | FR-03 | Classification Decision_Record written | `src/pipeline.py` (classify node) |
| `4.8` | FR-04 | `sources_used` holds `doc_id` and score pairs | `src/pipeline.py` (route node) |
| `5.1` | FR-05 | Same inputs give the same routing decision | `src/pipeline.py` (route node) |
| `5.6` | FR-05 | Escalation carries a drafted summary and passages | `src/pipeline.py` (escalation) |
| `5.7` | FR-05 | Routing record has reason and `threshold_applied` | `src/pipeline.py` (route node) |
| `6.1` | FR-06 | Answer in the defined JSON structure | `src/pipeline.py` (generate node) |
| `6.4` | FR-06 | Information not available sets could-answer false | `src/pipeline.py` (generate node) |
| `6.5` | FR-06 | Could-answer false escalates | `src/pipeline.py` (generate node, escalation) |
| `6.6` | FR-06 | Invalid generator output escalates with parse failure reason | `src/pipeline.py` (generate node) |
| `6.7` | FR-06 | Offline generation is extractive or escalates | `src/pipeline.py` (generate node) |
| `7.3` | FR-07 | Failed guardrail blocks and escalates | `src/pipeline.py` (validate node, escalation) |
| `7.9` | FR-07 | Validation record lists each guardrail result | `src/pipeline.py` (validate node) |
| `8.1` | FR-08 | Decision_Record carries all required fields | `src/pipeline.py`, `src/api.py` |
| `8.4` | FR-08 | Routing record for every ticket, including failures | `src/pipeline.py` |
| `8.6` | FR-08 | Log write failure retried, then escalated | `src/pipeline.py` |
| `9.5` | FR-09 | Both providers failed: generation escalates | `src/pipeline.py` (generate node) |
| `11.1` | FR-11 | Unhandled per-ticket exception escalates and continues | `src/pipeline.py` (error handler) |
| `11.2` | FR-11 | No retrieval hit escalates | `src/pipeline.py` (route node) |
| `11.3` | FR-11 | Provider timeout follows retry and fallback | `src/pipeline.py` (route node) |
| `12.4` | FR-12 | Kill switch active: ticket still classified and logged | `src/pipeline.py` (validate node) |
| `12.5` | FR-12 | Kill switch re-checked before release | `src/pipeline.py` (validate node) |
| `13.4` | FR-13 | Invalid ticket payload rejected with a logged record | `src/api.py` |
| `25.2` | FR-25 | Missing Automated_Label blocks the answer | `src/pipeline.py` (validate node) |
| `25.4` | FR-25 | Escalation draft marked as automated draft | `src/pipeline.py` (escalation) |

## 4. Identifiers for Requirements 21 to 25

These identifiers belong to the same convention. They are used in the requirement lists of the module docstrings and tasks. They are not yet written to `requirement_ids` by the pipeline, because Requirements 21 to 24 describe the Harness, repository and documentation rather than per-ticket decisions.

| FR | Requirement | Behaviour | Source modules | Tests |
|---|---|---|---|---|
| FR-21 | 21 | Run provenance and append-only run history, `--run-count` | `evaluation/run_history.py`, `evaluation/harness.py` | run-history tests under `tests/` (file name set by the task that adds them) |
| FR-22 | 22 | Secret_Scan, `.env` and `storage/` untracked, `data/` file size limit, required top-level layout | `scripts/repo_scan.py`, `.gitignore`, `.github/workflows/ci.yml` | `tests/test_repo_hygiene.py` (planned) |
| FR-23 | 23 | Attribution of third-party and model-generated code | `docs/ATTRIBUTION.md` | `tests/test_attribution.py` (planned) |
| FR-24 | 24 | Newcomer README and clean-checkout rehearsal | `README.md`, `.github/workflows/ci.yml` | `tests/test_readme.py` (planned) |
| FR-25 | 25 | Automated_Label, human route and automated draft banner (`25.2` and `25.4` are used in code) | `src/config.py`, `src/generate.py`, `src/guardrails.py`, `src/route.py`, `src/pipeline.py` | `tests/test_acceptance.py::test_a7_*` and disclosure tests under `tests/` (file name set by the task that adds them) |

Test file names for FR-22, FR-23 and FR-24 follow the plan in `tasks.md`. The files do not exist yet and are confirmed when those tasks complete.
