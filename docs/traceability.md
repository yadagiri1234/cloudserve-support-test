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

The one-row-per-requirement coverage table for Requirements 1 to 38 is in section 6.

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
| FR-22 | 22 | Secret_Scan, `.env` and `storage/` untracked, `.env.example` committed and complete (placeholders only), `data/` file size limit, required top-level layout | `scripts/repo_scan.py`, `.env.example`, `src/config.py` (`CONFIG_ENV_VARS`, `CONFIG_SECRET_VARS`), `.gitignore`, `.github/workflows/ci.yml` | `tests/test_repo_hygiene.py` (planned) |
| FR-23 | 23 | Attribution of third-party and model-generated code | `docs/ATTRIBUTION.md` | `tests/test_attribution.py` (planned) |
| FR-24 | 24 | Newcomer README (step 3 copies `.env.example`) and clean-checkout rehearsal | `README.md`, `.env.example`, `.github/workflows/ci.yml` | `tests/test_readme.py` (planned) |
| FR-25 | 25 | Automated_Label, human route and automated draft banner (`25.2` and `25.4` are used in code) | `src/config.py`, `src/generate.py`, `src/guardrails.py`, `src/route.py`, `src/pipeline.py` | `tests/test_acceptance.py::test_a7_*` and disclosure tests under `tests/` (file name set by the task that adds them) |

Test file names for FR-22, FR-23 and FR-24 follow the plan in `tasks.md`. The files do not exist yet and are confirmed when those tasks complete.

## 5. Identifiers for Requirements 26 to 38 (documentation track)

The documentation track generates drafts under `docs/submission/` from real data. `FR-nn` identifies Requirement `nn`, as in section 1. These identifiers appear in module docstrings and tasks. They are not written to `requirement_ids`, because the generators do not process tickets. All generator modules share `evaluation/drafts/common.py` (banner, `TODO(user)` markers, suggestion label, marked-region writer).

| FR | Requirement | Behaviour | Generator module | Tests |
|---|---|---|---|---|
| FR-26 | 26 | Draft conventions: banner, `TODO(user)` for judgement fields, evidence citations, no fabricated hours, signatures, names or dates | `evaluation/drafts/common.py`, `evaluation/drafts/build_all.py` | `tests/test_draft_conventions.py` |
| FR-27 | 27 | Discovery statistics from the development tickets with stable Evidence_IDs | `evaluation/discovery_analysis.py` | `tests/test_stage_drafts.py` |
| FR-28 | 28 | Stage 1 discovery workbook draft | `evaluation/drafts/stage1.py` | `tests/test_stage_drafts.py` |
| FR-29 | 29 | Stage 2 PRD v1 draft citing Evidence_IDs | `evaluation/drafts/stage2_prd.py` | `tests/test_stage_drafts.py` |
| FR-30 | 30 | Stage 3 prompt library draft linked to prompt files | `evaluation/drafts/stage3_prompts.py` | `tests/test_stage_drafts.py` |
| FR-31 | 31 | Stage 4 sprint plan draft from `tasks.md`, no calendar content | `evaluation/drafts/stage4_sprint.py` | `tests/test_stage_drafts.py` |
| FR-32 | 32 | Stage 5 PRD revision log draft from real spec changes | `evaluation/drafts/stage5_revision_log.py` | `tests/test_stage_drafts.py` |
| FR-33 | 33 | Governance drafts: risk register, fairness audit, incident procedure, kill switch answers, declaration | `evaluation/drafts/governance.py` | `tests/test_governance_drafts.py` |
| FR-34 | 34 | Effort log template, write-once, no invented hours | `evaluation/drafts/effort_log.py` | `tests/test_stage_drafts.py`, `tests/test_draft_conventions.py` |
| FR-35 | 35 | Report skeleton in submission guide order | `evaluation/drafts/report_skeleton.py` | `tests/test_stage_drafts.py` |
| FR-36 | 36 | Video script outline | `evaluation/drafts/video_outline.py` | `tests/test_stage_drafts.py` |
| FR-37 | 37 | Submission archive checker (`04_Source_Code` requires `.env.example`, forbids `.env`) | `evaluation/check_submission.py` | `tests/test_check_submission.py` |
| FR-38 | 38 | Final submission checklist | `evaluation/drafts/final_checklist.py` | `tests/test_stage_drafts.py` |

`tests/test_traceability.py` is planned in task 25.7 and will check the Requirements 1 to 38 coverage table of task 25.6. The other test files above exist. Which test file covers a given draft is confirmed by tasks 25.4 to 25.7.

## 6. Coverage table (Requirements 1-38)

One row per requirement. `Task` lists the main implementing tasks of `tasks.md` in the spec directory `.kiro/specs/cloudserve-support-triage-system/`, taken from the `_Requirements:_` tags. `Design component` uses the component names of `design.md`. `Source module` comes from `REQUIREMENT_SOURCE_MODULES` in `evaluation/drafts/governance.py`. `Test` names an existing test that exercises the requirement. `tests/test_traceability.py` (task 25.7) checks this table.

| Requirement | Design component | Task | Source module | Test |
| --- | --- | --- | --- | --- |
| 1 | Configuration and setup (components 13, 16) | 1.1, 13.2, 13.5, 27.1 | requirements.txt + src/config.py | tests/test_acceptance.py::test_a1_harness_runs_on_tiny_fixture |
| 2 | 1. Ingest | 2.1, 2.2 | src/ingest.py | tests/test_acceptance.py::test_a2_four_channels_normalise_to_one_representation |
| 3 | 2. Classifier | 5.8, 5.12, 5.19 | src/classify.py | tests/test_acceptance.py::test_a3_classification_has_intent_urgency_and_bounded_confidence |
| 4 | 3. Retriever | 3.1, 3.2, 5.14 | src/retrieve.py | tests/test_acceptance.py::test_a4_retrieval_passages_resolve_to_corpus |
| 5 | 4. Router | 5.12, 5.14, 9.9 | src/route.py | tests/test_acceptance.py::test_a5_routing_is_deterministic |
| 6 | 5. Generator | 7.1, 7.13 | src/generate.py | tests/test_acceptance.py::test_a6_citations_resolve_to_retrieved_passages |
| 7 | 6. Validator / Guardrails | 7.5, 7.13 | src/guardrails.py | tests/test_acceptance.py::test_a7_guardrail_blocks_engineered_answer |
| 8 | 7. Decision log | 5.1, 5.19, 9.3 | src/logging_store.py | tests/test_acceptance.py::test_a8_decision_log_reconciles_with_tickets |
| 9 | 8. LLM provider layer | 5.4, 7.13 | src/llm_providers.py | tests/test_acceptance.py::test_a11_no_key_runs_offline_and_continues |
| 10 | 2. Classifier; 5. Generator (offline paths) | 3.1, 5.4, 5.8 | src/classify.py + src/generate.py | tests/test_acceptance.py::test_a11_no_key_runs_offline_and_continues |
| 11 | 12. LangGraph pipeline | 1.3, 5.19, 9.3 | src/pipeline.py | tests/test_acceptance.py::test_a11_malformed_input_escalates_without_crash |
| 12 | 9. Kill switch | 5.13, 5.14, 7.13 | src/kill_switch.py | tests/test_acceptance.py::test_a11_empty_retrieval_escalates |
| 13 | 10. FastAPI service | 11.2 | src/api.py | tests/test_readme.py::test_rehearse_steps_in_order_with_expected_result |
| 14 | 11. Metrics | 5.4, 11.1, 11.2 | src/metrics.py + grafana/dashboard.json | tests/test_acceptance.py::test_a10_metrics_report_files_produced |
| 15 | 13. Evaluation harness and run history | 1.3, 5.12, 9.1 | evaluation/harness.py | tests/test_acceptance.py::test_a9_unattended_run_over_fixture_has_no_skipped_tickets |
| 16 | 13. Evaluation harness and run history | 9.1, 9.2, 9.3 | evaluation/metrics_calc.py | tests/test_acceptance.py::test_a10_metrics_report_files_produced |
| 17 | Prompt register and loader (components 2, 5) | 1.2, 5.1 | src/prompts.py | tests/test_stage_drafts.py::test_library_links_only_existing_prompt_files |
| 18 | CI workflow and test layout (components 14, 16) | 13.1, 13.4, 13.5 | .github/workflows/ci.yml | tests/test_acceptance.py::test_a12_documented_test_command_exists_in_readme |
| 19 | 17. Fairness and tier reporting | 5.14, 7.5, 9.2 | evaluation/report.py | tests/test_acceptance.py::test_a10_metrics_report_files_produced |
| 20 | 25. Traceability completeness checker | 13.3, 13.4, 25.3 | evaluation/drafts/traceability_check.py | tests/test_coverage.py::test_each_acceptance_criterion_maps_to_an_existing_test |
| 21 | 13. Evaluation harness and run history | 9.3, 9.11 | evaluation/run_history.py | tests/test_acceptance.py::test_a10_metrics_report_files_produced |
| 22 | 14. Repository scanner | 1.1, 13.1, 13.6, 27.1 | scripts/repo_scan.py | tests/test_repo_hygiene.py::test_no_secrets_in_tracked_files |
| 23 | 15. Attribution | 13.2, 13.10, 13.11 | docs/ATTRIBUTION.md | tests/test_attribution.py::test_attribution_file_has_content |
| 24 | 16. README and clean-checkout rehearsal | 13.2, 13.5, 13.13, 27.1 | scripts/rehearse_clean_checkout.py | tests/test_readme.py::test_rehearse_steps_in_order_with_expected_result |
| 25 | 5. Generator; 6. Validator / Guardrails | 1.1, 5.14, 7.1 | src/generate.py + src/guardrails.py | tests/test_acceptance.py::test_a7_pipeline_escalates_when_guardrail_blocks |
| 26 | 18. Draft conventions module | 15.1, 16.6, 18.1 | evaluation/drafts/common.py | tests/test_draft_conventions.py::test_every_generated_draft_starts_with_banner |
| 27 | 19. Discovery analysis script | 16.1, 25.2 | evaluation/discovery_analysis.py | tests/test_stage_drafts.py::test_findings_define_evidence_ids |
| 28 | 20. Stage draft generators | 16.6, 18.3, 25.2 | evaluation/drafts/stage1.py | tests/test_stage_drafts.py::test_stage1_cites_only_known_evidence_ids |
| 29 | 20. Stage draft generators | 18.1, 18.3, 25.2 | evaluation/drafts/stage2_prd.py | tests/test_stage_drafts.py::test_prd_cites_only_known_evidence_ids |
| 30 | 20. Stage draft generators | 18.2, 18.3, 25.2 | evaluation/drafts/stage3_prompts.py | tests/test_stage_drafts.py::test_library_links_only_existing_prompt_files |
| 31 | 20. Stage draft generators | 19.1, 25.1, 25.2 | evaluation/drafts/stage4_sprint.py | tests/test_draft_conventions.py::test_generated_drafts_have_no_schedule_content |
| 32 | 20. Stage draft generators | 19.2, 25.2 | evaluation/drafts/stage5_revision_log.py | tests/test_draft_conventions.py::test_every_generator_produced_a_draft |
| 33 | 21. Governance draft generators | 21.1, 21.5, 25.1 | evaluation/drafts/governance.py | tests/test_governance_drafts.py::test_generate_risk_register_succeeds_on_real_repository |
| 34 | 22. Effort log generator | 21.2, 25.1, 25.2 | evaluation/drafts/effort_log.py | tests/test_draft_conventions.py::test_generated_drafts_hold_only_blank_todo_or_suggestion_values |
| 35 | 23. Report skeleton and video outline generators | 21.3, 23.1, 25.1 | evaluation/drafts/report_skeleton.py | tests/test_draft_conventions.py::test_generated_format_figures_are_labelled |
| 36 | 23. Report skeleton and video outline generators | 21.4, 23.1, 25.2 | evaluation/drafts/video_outline.py | tests/test_draft_conventions.py::test_generated_format_figures_are_labelled |
| 37 | 24. Archive checker and final checklist | 22.1, 22.2, 27.1 | evaluation/check_submission.py | tests/test_check_submission.py::test_passing_archive_exits_zero |
| 38 | 24. Archive checker and final checklist | 22.6, 25.1, 25.2 | evaluation/drafts/final_checklist.py | tests/test_draft_conventions.py::test_every_generator_produced_a_draft |
