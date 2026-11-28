<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Stage 2: Product Requirements Document

## 1. Document control

| Field | Value |
|---|---|
| Version | v1 |
| Written by | TODO(user): author |
| Date | TODO(user): document date |
| Status | Draft for review |
| Approved by | TODO(user): approver |

## 2. The problem in one paragraph

TODO(user): problem statement (copy from the Stage 1 problem statement)

## 3. Who this is for

| User group | What they need from this system | What they currently do instead | How you will know it worked for them |
|---|---|---|---|
| Customers raising tickets | TODO(user): needs | TODO(user): current workaround | TODO(user): success signal |
| Tier one support agents | TODO(user): needs | TODO(user): current workaround | TODO(user): success signal |
| Tier two and specialist agents | TODO(user): needs | TODO(user): current workaround | TODO(user): success signal |
| The head of support | TODO(user): needs | TODO(user): current workaround | TODO(user): success signal |

## 4. Functional requirements

| ID | Requirement | Priority | Discovery evidence | Acceptance criteria |
|---|---|---|---|---|
| FR-01 | Clean-checkout setup and single-command operation | TODO(user): priority | NO EVIDENCE - user to justify or remove | 1.1: THE System SHALL provide a `requirements.txt` in which every pinned dependency version resolves together with the others under `pip install -r requirements.txt` on Python 3.10 or later without conflicts. |
| FR-02 | Multi-channel ticket ingestion | TODO(user): priority | EV-056, EV-057, EV-058, EV-059 (source: findings.json, Evidence_IDs) | 2.1: WHEN a ticket with channel `email`, `chat`, `docs_comment`, or `forum` is received, THE Ingest_Stage SHALL produce a Normalised_Ticket containing ticket_id, channel, subject, body, received_at, customer_id, customer_tier, customer_region, language_fluency, and the original raw text. |
| FR-03 | Intent and urgency classification | TODO(user): priority | EV-098, EV-099, EV-100, EV-101, EV-102, EV-103, EV-104, EV-105, EV-106, EV-107, EV-108, EV-109, EV-110, EV-111, EV-112, EV-113, EV-114, EV-115, EV-116, EV-117, EV-118, EV-119, EV-132, EV-133, EV-134 (source: findings.json, Evidence_IDs) | 3.6: THE Classifier SHALL achieve at least 85% precision for each intent class that the Routing_Threshold allows to auto_respond, measured on the development set. |
| FR-04 | Documentation retrieval | TODO(user): priority | EV-001, EV-121 (source: findings.json, Evidence_IDs) | 4.1: THE Retriever SHALL index the Corpus by splitting each document into Passages, using a documented chunking strategy, and keying each Passage by `doc_id` and chunk identifier. |
| FR-05 | Deterministic routing | TODO(user): priority | EV-074, EV-075, EV-120, EV-128 (source: findings.json, Evidence_IDs) | 5.9: WHEN the Harness runs on the development set, THE System SHALL escalate all 87 tickets labelled `must_not_auto_respond` true. |
| FR-06 | Grounded answer generation with citations | TODO(user): priority | EV-001 (source: findings.json, Evidence_IDs) | 6.1: WHEN the Router returns `auto_respond`, THE Generator SHALL produce an answer in a defined JSON structure containing the answer text, the list of Citations, and a flag indicating whether the Generator could answer. |
| FR-07 | Blocking guardrails | TODO(user): priority | NO EVIDENCE - user to justify or remove | 7.11: THE System SHALL achieve zero PII from ticket authors or other customers in released outbound answers across the development and validation sets. 7.12: THE System SHALL achieve a hallucination rate of at most 5% and a citation accuracy of at least 95% on released answers, as measured by the Harness. |
| FR-08 | Persistent, reconciling decision log | TODO(user): priority | NO EVIDENCE - user to justify or remove | 8.5: WHEN the Harness completes, THE Harness SHALL verify that every processed ticket_id has at least one routing-stage Decision_Record and every ticket has exactly one final action of `auto_respond` or `escalate`, and write the reconciliation result to the Metrics_Report. |
| FR-09 | LLM provider selection, retry, and fallback | TODO(user): priority | NO EVIDENCE - user to justify or remove | 9.1: THE System SHALL select the Primary_Provider from the `LLM_PROVIDER` environment variable with default value `openrouter`, and the Fallback_Provider from `LLM_FALLBACK_PROVIDER` with default value `groq`. |
| FR-10 | Graceful degradation without key or network | TODO(user): priority | NO EVIDENCE - user to justify or remove | 10.1: WHEN no API key is configured for either provider, THE System SHALL enter Offline_Mode and continue processing without raising an error. |
| FR-11 | Failure handling and resilience | TODO(user): priority | NO EVIDENCE - user to justify or remove | 11.1: IF an unhandled exception occurs while processing one ticket, THEN THE System SHALL escalate that ticket, write a Decision_Record with the error type, and continue with the next ticket. |
| FR-12 | Kill switch | TODO(user): priority | NO EVIDENCE - user to justify or remove | 12.3: WHEN the Kill_Switch state changes, THE System SHALL apply the new state to the next ticket processed, within 5 seconds, without a restart. |
| FR-13 | FastAPI service | TODO(user): priority | EV-056, EV-057, EV-058, EV-059 (source: findings.json, Evidence_IDs) | 13.1: WHEN the command `python -m src.api` is run, THE API_Service SHALL start and listen on a configurable host and port. |
| FR-14 | Prometheus metrics and Grafana dashboard | TODO(user): priority | NO EVIDENCE - user to justify or remove | 14.1: THE API_Service SHALL expose the Metrics_Endpoint at `/metrics` in Prometheus text format. |
| FR-15 | Evaluation harness | TODO(user): priority | NO EVIDENCE - user to justify or remove | 15.1: WHEN the command `python -m evaluation.harness --input <path> --output <dir>` is run, THE Harness SHALL process every ticket in the input file regardless of file size and produce either a sent answer or a logged escalation for each ticket. |
| FR-16 | Metrics report contents | TODO(user): priority | EV-047, EV-048, EV-049, EV-050, EV-051 (source: findings.json, Evidence_IDs) | 16.7: THE Metrics_Report SHALL use these targets: FCR at least 60%, mean response time under 5 minutes, CSAT proxy at least 4.0, escalation rate at most 30%, classification precision at least 85%, hallucination rate at most 5%, citation accuracy at least 95%, p95 latency under 3 seconds, availability at least 99.5%, zero PII in outbound answers, cross-group variation under 5 percentage points, calibration error within 5 percentage points, and decision-log completeness of 100%. |
| FR-17 | Prompt versioning and register | TODO(user): priority | NO EVIDENCE - user to justify or remove | 17.1: THE System SHALL store each prompt as a file under `prompts/` with a version identifier in the form `PR-<nn> v<major>.<minor>`. |
| FR-18 | Test suite and continuous integration | TODO(user): priority | NO EVIDENCE - user to justify or remove | 18.1: WHEN the command `python -m pytest tests/ -v` is run on a clean checkout with no API key and no network, THE test suite SHALL execute and pass. |
| FR-19 | Fairness and bias reporting | TODO(user): priority | EV-064, EV-065, EV-066, EV-067, EV-071, EV-072, EV-073, EV-122, EV-126, EV-127 (source: findings.json, Evidence_IDs) | 19.1: WHEN the Harness computes fairness figures, THE Harness SHALL segment tickets by `customer_tier`, `customer_region`, and `language_fluency`. |
| FR-20 | Traceability | TODO(user): priority | NO EVIDENCE - user to justify or remove | 20.1: THE System SHALL define a requirement identifier (for example `FR-03`) for each stage behaviour and use the identifier in the `requirement_ids` field of Decision_Records. |
| FR-21 | Run provenance and run history | TODO(user): priority | NO EVIDENCE - user to justify or remove | 21.1: WHEN the Harness completes a run, THE Harness SHALL append one JSON object to the Run_History_File containing the run timestamp in UTC, the system version, the ticket count, the input file name, the run mode, and the output directory. |
| FR-22 | Repository hygiene and credential safety | TODO(user): priority | NO EVIDENCE - user to justify or remove | 22.1: THE System SHALL contain no API key, token, or password in any tracked file or in the git history. |
| FR-23 | Attribution of third-party and model-generated code | TODO(user): priority | NO EVIDENCE - user to justify or remove | 23.1: THE System SHALL provide the Attribution_File listing each third-party library, code snippet, and dataset used, with source and licence. |
| FR-24 | Newcomer README validated by clean-checkout rehearsal | TODO(user): priority | NO EVIDENCE - user to justify or remove | 24.1: THE README SHALL open with a description of the System that assumes no prior knowledge of the project or the pack. |
| FR-25 | Customer disclosure of automated drafts | TODO(user): priority | NO EVIDENCE - user to justify or remove | 25.1: WHEN the System releases an `auto_respond` answer, THE Generator SHALL include the Automated_Label in the customer-facing text. |

## 5. Non-functional requirements

| ID | Category | Requirement | Discovery evidence | How it will be verified |
|---|---|---|---|---|
| NFR-01 | Latency | p95 latency under 3 seconds per ticket | NO EVIDENCE - user to justify or remove | Harness Metrics_Report p95 latency (Requirement 16.3, 16.7) |
| NFR-02 | Availability | At least 99.5% of tickets reach a final action without an unhandled error | NO EVIDENCE - user to justify or remove | Harness availability figure (Requirement 16.11) |
| NFR-03 | Accuracy | Classification precision at least 85%, hallucination rate at most 5%, citation accuracy at least 95% | EV-001 (source: findings.json, Evidence_IDs) | Harness Metrics_Report technical and governance figures |
| NFR-04 | Privacy | Zero PII in released outbound answers | NO EVIDENCE - user to justify or remove | Harness PII detection count over the development and validation sets (Requirement 7.11) |
| NFR-05 | Auditability | Decision-log completeness of 100%, every ticket reconciled | NO EVIDENCE - user to justify or remove | Harness reconciliation result (Requirement 8.5) |
| NFR-06 | Fairness | Cross-group variation under 5 percentage points for tier, region and language fluency | EV-064, EV-065, EV-066, EV-067, EV-071, EV-072, EV-073, EV-122, EV-126, EV-127 (source: findings.json, Evidence_IDs) | Harness fairness tables (Requirement 16.5) |
| NFR-07 | Cost | TODO(user): requirement statement | NO EVIDENCE - user to justify or remove | TODO(user): verification |

## 6. What is deliberately out of scope

| Not building | Why not | What would have to change for this to be reconsidered |
|---|---|---|
| TODO(user): excluded item | TODO(user): reason | TODO(user): reconsideration condition |
| TODO(user): excluded item | TODO(user): reason | TODO(user): reconsideration condition |
| TODO(user): excluded item | TODO(user): reason | TODO(user): reconsideration condition |

## 7. Assumptions and their consequences

| Assumption | Why you believe it | What happens if it is false | How you will find out |
|---|---|---|---|
| TODO(user): assumption | TODO(user): basis | TODO(user): consequence | TODO(user): check |
| TODO(user): assumption | TODO(user): basis | TODO(user): consequence | TODO(user): check |
| TODO(user): assumption | TODO(user): basis | TODO(user): consequence | TODO(user): check |

## 8. Success measures

Targets come from Requirement 16.7. Baselines are measured history values from the Findings_File where one exists.

| Measure | Baseline | Target | Measured how | Client-approved wording | Reported by |
|---|---|---|---|---|---|
| First contact resolution | 0.438 (source: findings.json, EV-048) | >= 60% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Mean response time | TODO(user): baseline | < 5 minutes | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| CSAT proxy | 2.972 (source: findings.json, EV-049) | >= 4.0 | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Escalation rate | 0.562 (source: findings.json, EV-047) | <= 30% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Classification precision | TODO(user): baseline | >= 85% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Hallucination rate | TODO(user): baseline | <= 5% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Citation accuracy | TODO(user): baseline | >= 95% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| p95 latency | TODO(user): baseline | < 3 seconds | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Availability | TODO(user): baseline | >= 99.5% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| PII in outbound answers | TODO(user): baseline | zero | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Cross-group variation | TODO(user): baseline | < 5 percentage points | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Calibration error | TODO(user): baseline | within 5 percentage points | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |
| Decision-log completeness | TODO(user): baseline | 100% | Harness Metrics_Report (Requirement 16) | TODO(user): client-approved wording | TODO(user): reported by |

## 9. Open questions

| Question | Why it matters | Owner | Resolve by |
|---|---|---|---|
| Requirements without discovery evidence: FR-01, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-14, FR-15, FR-17, FR-18, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25, NFR-01, NFR-02, NFR-04, NFR-05, NFR-07 | Each needs a justification or removal | TODO(user): owner | TODO(user): resolution |
| TODO(user): question | TODO(user): why it matters | TODO(user): owner | TODO(user): resolution |
| TODO(user): question | TODO(user): why it matters | TODO(user): owner | TODO(user): resolution |

## Traceability chain

One row per requirement identifier. Prompt identifiers come from `prompts/REGISTER.md`; source modules and tests come from `docs/traceability.md`.

| Requirement | Evidence_IDs | Prompt identifier | Source module | Test identifier |
|---|---|---|---|---|
| FR-01 | NO EVIDENCE - user to justify or remove | none | README.md, requirements.txt, src/config.py, src/logging_store.py, evaluation/harness.py, .github/workflows/ci.yml, src/pipeline.py, src/ingest.py | tests/test_acceptance.py::test_a1_*, tests/test_acceptance.py::test_a9_* |
| FR-02 | EV-056, EV-057, EV-058, EV-059 (source: findings.json, Evidence_IDs) | none | src/ingest.py | tests/test_acceptance.py::test_a2_* |
| FR-03 | EV-098, EV-099, EV-100, EV-101, EV-102, EV-103, EV-104, EV-105, EV-106, EV-107, EV-108, EV-109, EV-110, EV-111, EV-112, EV-113, EV-114, EV-115, EV-116, EV-117, EV-118, EV-119, EV-132, EV-133, EV-134 (source: findings.json, Evidence_IDs) | PR-01 v1.0 | src/classify.py, src/calibration.py, evaluation/calibrate.py, config/offline_classifier.json, config/routing_config.json | tests/test_acceptance.py::test_a3_* |
| FR-04 | EV-001, EV-121 (source: findings.json, Evidence_IDs) | none | src/retrieve.py | tests/test_acceptance.py::test_a4_* |
| FR-05 | EV-074, EV-075, EV-120, EV-128 (source: findings.json, Evidence_IDs) | none | src/route.py, src/config.py, config/routing_config.json, evaluation/calibrate.py | tests/test_acceptance.py::test_a5_* |
| FR-06 | EV-001 (source: findings.json, Evidence_IDs) | PR-03 v1.0 | src/generate.py, src/prompts.py, prompts/build/PR-03_generate.md | tests/test_acceptance.py::test_a6_* |
| FR-07 | NO EVIDENCE - user to justify or remove | none | src/guardrails.py, src/pii.py, src/pipeline.py | tests/test_acceptance.py::test_a7_* |
| FR-08 | NO EVIDENCE - user to justify or remove | none | src/logging_store.py, src/pipeline.py, evaluation/harness.py | tests/test_acceptance.py::test_a8_* |
| FR-09 | NO EVIDENCE - user to justify or remove | none | src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py, src/pipeline.py, src/ingest.py | tests/test_acceptance.py::test_a11_* |
| FR-10 | NO EVIDENCE - user to justify or remove | none | src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py, src/pipeline.py, src/ingest.py | tests/test_acceptance.py::test_a11_* |
| FR-11 | NO EVIDENCE - user to justify or remove | none | evaluation/harness.py, src/pipeline.py, src/ingest.py, src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py | tests/test_acceptance.py::test_a9_*, tests/test_acceptance.py::test_a11_* |
| FR-12 | NO EVIDENCE - user to justify or remove | none | src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py, src/pipeline.py, src/ingest.py | tests/test_acceptance.py::test_a11_* |
| FR-13 | EV-056, EV-057, EV-058, EV-059 (source: findings.json, Evidence_IDs) | none | none | none |
| FR-14 | NO EVIDENCE - user to justify or remove | none | none | none |
| FR-15 | NO EVIDENCE - user to justify or remove | none | evaluation/harness.py, src/pipeline.py, src/ingest.py, evaluation/metrics_calc.py, evaluation/report.py, evaluation/run_history.py | tests/test_acceptance.py::test_a9_*, tests/test_acceptance.py::test_a10_* |
| FR-16 | EV-047, EV-048, EV-049, EV-050, EV-051 (source: findings.json, Evidence_IDs) | none | evaluation/harness.py, evaluation/metrics_calc.py, evaluation/report.py, evaluation/run_history.py | tests/test_acceptance.py::test_a10_* |
| FR-17 | NO EVIDENCE - user to justify or remove | none | none | none |
| FR-18 | NO EVIDENCE - user to justify or remove | none | tests/, .github/workflows/ci.yml, scripts/repo_scan.py, README.md | tests/test_acceptance.py::test_a12_* |
| FR-19 | EV-064, EV-065, EV-066, EV-067, EV-071, EV-072, EV-073, EV-122, EV-126, EV-127 (source: findings.json, Evidence_IDs) | none | none | none |
| FR-20 | NO EVIDENCE - user to justify or remove | none | none | none |
| FR-21 | NO EVIDENCE - user to justify or remove | none | evaluation/run_history.py, evaluation/harness.py | tests/ |
| FR-22 | NO EVIDENCE - user to justify or remove | none | scripts/repo_scan.py, .env.example, src/config.py, CONFIG_ENV_VARS, CONFIG_SECRET_VARS, .gitignore, .github/workflows/ci.yml | tests/test_repo_hygiene.py |
| FR-23 | NO EVIDENCE - user to justify or remove | none | docs/ATTRIBUTION.md | tests/test_attribution.py |
| FR-24 | NO EVIDENCE - user to justify or remove | none | README.md, requirements.txt, src/config.py, src/logging_store.py, evaluation/harness.py, .github/workflows/ci.yml, .env.example | tests/test_acceptance.py::test_a1_*, tests/test_readme.py |
| FR-25 | NO EVIDENCE - user to justify or remove | PR-03 v1.0 | src/guardrails.py, src/pii.py, src/pipeline.py, src/config.py, src/generate.py, src/route.py | tests/test_acceptance.py::test_a7_*, tests/ |
| NFR-01 | NO EVIDENCE - user to justify or remove | none | evaluation/harness.py, evaluation/metrics_calc.py, evaluation/report.py, evaluation/run_history.py | tests/test_acceptance.py::test_a10_* |
| NFR-02 | NO EVIDENCE - user to justify or remove | none | evaluation/harness.py, evaluation/metrics_calc.py, evaluation/report.py, evaluation/run_history.py, src/pipeline.py, src/ingest.py, src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py | tests/test_acceptance.py::test_a10_*, tests/test_acceptance.py::test_a9_*, tests/test_acceptance.py::test_a11_* |
| NFR-03 | EV-001 (source: findings.json, Evidence_IDs) | PR-01 v1.0 | src/classify.py, src/calibration.py, evaluation/calibrate.py, config/offline_classifier.json, config/routing_config.json, src/guardrails.py, src/pii.py, src/pipeline.py | tests/test_acceptance.py::test_a3_*, tests/test_acceptance.py::test_a7_* |
| NFR-04 | NO EVIDENCE - user to justify or remove | none | src/guardrails.py, src/pii.py, src/pipeline.py | tests/test_acceptance.py::test_a7_* |
| NFR-05 | NO EVIDENCE - user to justify or remove | none | src/logging_store.py, src/pipeline.py, evaluation/harness.py | tests/test_acceptance.py::test_a8_* |
| NFR-06 | EV-064, EV-065, EV-066, EV-067, EV-071, EV-072, EV-073, EV-122, EV-126, EV-127 (source: findings.json, Evidence_IDs) | none | evaluation/harness.py, evaluation/metrics_calc.py, evaluation/report.py, evaluation/run_history.py | tests/test_acceptance.py::test_a10_* |
| NFR-07 | NO EVIDENCE - user to justify or remove | none | src/llm_providers.py, src/classify.py, src/retrieve.py, src/kill_switch.py, src/pipeline.py, src/ingest.py | tests/test_acceptance.py::test_a11_* |
<!-- GENERATED:END -->
