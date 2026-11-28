<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Stage 3: Prompt Library

## 1. From requirement to specification

| Requirement ID | Input | Output structure | Acceptance statement |
|---|---|---|---|
| 1.1 | TODO(user): input | provide a `requirements.txt` in which every pinned dependency version resolves together with the others under `pip install -r requirements.txt` on Python 3.10 or later without conflicts | THE System SHALL provide a `requirements.txt` in which every pinned dependency version resolves together with the others under `pip install -r requirements.txt` on Python 3.10 or later without conflicts. |
| 1.2 | TODO(user): input | provide a README with ordered steps covering environment creation, dependency installation, copying `.env.example` to `.env` and then filling in the values, API_Service start, Harness run, and test run | THE System SHALL provide a README with ordered steps covering environment creation, dependency installation, copying `.env.example` to `.env` and then filling in the values, API_Service start, Harness run, and test run. |
| 1.3 | TODO(user): input | provide an Env_Example_File containing every environment variable the System reads, with Placeholder_Values and no real credentials, THE README SHALL list the same variables with their default values and a placeholder form for secrets, and THE System SHALL keep `.env` git-ignored and untracked | THE System SHALL provide an Env_Example_File containing every environment variable the System reads, with Placeholder_Values and no real credentials, THE README SHALL list the same variables with their default values and a placeholder form for secrets, and THE System SHALL keep `.env` git-ignored and untracked. |
| 1.4 | TODO(user): input | contain no credentials, API keys, or tokens in any tracked file | THE System SHALL contain no credentials, API keys, or tokens in any tracked file. |
| 1.5 | WHEN the Harness is started with no `.env` file present | complete the run using default configuration values | WHEN the Harness is started with no `.env` file present, THE System SHALL complete the run using default configuration values. |
| 1.6 | TODO(user): input | locate the Corpus, prompts, and storage paths relative to the repository root so that the run works from any clone directory | THE System SHALL locate the Corpus, prompts, and storage paths relative to the repository root so that the run works from any clone directory. |
| 1.7 | TODO(user): input | create the storage directory and the Decision_Log schema on first use without a manual setup step | THE System SHALL create the storage directory and the Decision_Log schema on first use without a manual setup step. |
| 1.8 | WHEN the Harness is run on a clean checkout on a machine other than the development machine | process the full Evaluation_Input_File unattended without manual input, restart, or retry | WHEN the Harness is run on a clean checkout on a machine other than the development machine, THE System SHALL process the full Evaluation_Input_File unattended without manual input, restart, or retry. |
| 2.1 | WHEN a ticket with channel `email`, `chat`, `docs_comment`, or `forum` is received | produce a Normalised_Ticket containing ticket_id, channel, subject, body, received_at, customer_id, customer_tier, customer_region, language_fluency, and the original raw text | WHEN a ticket with channel `email`, `chat`, `docs_comment`, or `forum` is received, THE Ingest_Stage SHALL produce a Normalised_Ticket containing ticket_id, channel, subject, body, received_at, customer_id, customer_tier, customer_region, language_fluency, and the original raw text. |
| 2.2 | TODO(user): input | preserve the original text and the Ticket_Channel unchanged in the Normalised_Ticket | THE Ingest_Stage SHALL preserve the original text and the Ticket_Channel unchanged in the Normalised_Ticket. |
| 2.3 | IF a ticket field is missing or null, THEN | substitute a defined default value and continue processing | IF a ticket field is missing or null, THEN THE Ingest_Stage SHALL substitute a defined default value and continue processing. |
| 2.4 | IF a ticket body is empty or whitespace only, THEN | produce a Normalised_Ticket flagged as empty and THE Router SHALL escalate the ticket | IF a ticket body is empty or whitespace only, THEN THE Ingest_Stage SHALL produce a Normalised_Ticket flagged as empty and THE Router SHALL escalate the ticket. |
| 2.5 | IF a ticket contains control characters, invalid Unicode sequences, or non-Latin text, THEN | normalise the text without raising an exception | IF a ticket contains control characters, invalid Unicode sequences, or non-Latin text, THEN THE Ingest_Stage SHALL normalise the text without raising an exception. |
| 2.6 | IF a ticket has an unrecognised Ticket_Channel value, THEN | assign the channel value `unknown`, record the original value, and continue processing | IF a ticket has an unrecognised Ticket_Channel value, THEN THE Ingest_Stage SHALL assign the channel value `unknown`, record the original value, and continue processing. |
| 2.7 | IF a ticket has no ticket_id, THEN | generate a unique ticket_id and mark the ticket as generated-id in the Decision_Record reason | IF a ticket has no ticket_id, THEN THE Ingest_Stage SHALL generate a unique ticket_id and mark the ticket as generated-id in the Decision_Record reason. |
| 2.8 | IF a ticket record is not a JSON object, THEN | create a placeholder Normalised_Ticket flagged as malformed so that the ticket is escalated and logged | IF a ticket record is not a JSON object, THEN THE Ingest_Stage SHALL create a placeholder Normalised_Ticket flagged as malformed so that the ticket is escalated and logged. |
| 3.1 | WHEN a Normalised_Ticket is classified | return an intent class from the 22 intent classes found in the development set, an urgency level of `low`, `medium`, or `high`, and a Confidence between 0 and 1 inclusive | WHEN a Normalised_Ticket is classified, THE Classifier SHALL return an intent class from the 22 intent classes found in the development set, an urgency level of `low`, `medium`, or `high`, and a Confidence between 0 and 1 inclusive. |
| 3.2 | TODO(user): input | return the ranked alternative intent classes considered, each with a Confidence | THE Classifier SHALL return the ranked alternative intent classes considered, each with a Confidence. |
| 3.3 | IF the Classifier cannot classify a ticket, THEN | return the fallback class `unclear_request` with a Confidence of 0 rather than raising an exception | IF the Classifier cannot classify a ticket, THEN THE Classifier SHALL return the fallback class `unclear_request` with a Confidence of 0 rather than raising an exception. |
| 3.4 | TODO(user): input | calibrate Confidence on the development set so that, for the reported calibration table, the mean Confidence in each bin differs from the observed accuracy in that bin by no more than 5 percentage points | THE Classifier SHALL calibrate Confidence on the development set so that, for the reported calibration table, the mean Confidence in each bin differs from the observed accuracy in that bin by no more than 5 percentage points. |
| 3.5 | WHEN the Primary_Provider returns a malformed or unparseable classification response | treat the response as a classification failure and return the Offline_Classifier result | WHEN the Primary_Provider returns a malformed or unparseable classification response, THE Classifier SHALL treat the response as a classification failure and return the Offline_Classifier result. |
| 3.6 | TODO(user): input | achieve at least 85% precision for each intent class that the Routing_Threshold allows to auto_respond, measured on the development set | THE Classifier SHALL achieve at least 85% precision for each intent class that the Routing_Threshold allows to auto_respond, measured on the development set. |
| 3.7 | WHEN the Classifier produces a result | write a Decision_Record with stage `classification` containing the prediction, alternatives, model name and version, and prompt_version | WHEN the Classifier produces a result, THE System SHALL write a Decision_Record with stage `classification` containing the prediction, alternatives, model name and version, and prompt_version. |
| 4.1 | TODO(user): input | index the Corpus by splitting each document into Passages, using a documented chunking strategy, and keying each Passage by `doc_id` and chunk identifier | THE Retriever SHALL index the Corpus by splitting each document into Passages, using a documented chunking strategy, and keying each Passage by `doc_id` and chunk identifier. |
| 4.2 | WHEN a query is submitted | return up to `RETRIEVAL_TOP_K` Passages (default 5) ranked by descending relevance score | WHEN a query is submitted, THE Retriever SHALL return up to `RETRIEVAL_TOP_K` Passages (default 5) ranked by descending relevance score. |
| 4.3 | TODO(user): input | return only Passages whose `doc_id` and chunk identifier resolve to text present in the Corpus | THE Retriever SHALL return only Passages whose `doc_id` and chunk identifier resolve to text present in the Corpus. |
| 4.4 | IF no Passage reaches the configured relevance threshold, THEN | return an empty result | IF no Passage reaches the configured relevance threshold, THEN THE Retriever SHALL return an empty result. |
| 4.5 | WHEN the Retriever returns an empty result | escalate the ticket with the reason that no relevant documentation was found | WHEN the Retriever returns an empty result, THE Router SHALL escalate the ticket with the reason that no relevant documentation was found. |
| 4.6 | TODO(user): input | use the `doc_id` field, not `id`, to identify documents everywhere in code, logs, citations, and metrics | THE Retriever SHALL use the `doc_id` field, not `id`, to identify documents everywhere in code, logs, citations, and metrics. |
| 4.7 | IF the embedding model cannot be loaded, THEN | fall back to a lexical (keyword-weighted) index and continue operating | IF the embedding model cannot be loaded, THEN THE Retriever SHALL fall back to a lexical (keyword-weighted) index and continue operating. |
| 4.8 | WHEN the Retriever runs | write the returned `doc_id` and score pairs into the `sources_used` field of the Decision_Record | WHEN the Retriever runs, THE System SHALL write the returned `doc_id` and score pairs into the `sources_used` field of the Decision_Record. |
| 5.1 | WHEN the same Normalised_Ticket and the same classification and retrieval inputs are routed twice | return the same action and the same reason | WHEN the same Normalised_Ticket and the same classification and retrieval inputs are routed twice, THE Router SHALL return the same action and the same reason. |
| 5.2 | TODO(user): input | base the routing decision only on the classification result, the Confidence, the Routing_Threshold, the Must_Not_Auto_Respond_Class list, the retrieval result, the Kill_Switch state, and the empty-ticket flag, without invoking an LLM | THE Router SHALL base the routing decision only on the classification result, the Confidence, the Routing_Threshold, the Must_Not_Auto_Respond_Class list, the retrieval result, the Kill_Switch state, and the empty-ticket flag, without invoking an LLM. |
| 5.3 | WHEN the intent class is a Must_Not_Auto_Respond_Class | escalate the ticket regardless of Confidence | WHEN the intent class is a Must_Not_Auto_Respond_Class, THE Router SHALL escalate the ticket regardless of Confidence. |
| 5.4 | WHEN the Confidence is below the Routing_Threshold | escalate the ticket | WHEN the Confidence is below the Routing_Threshold, THE Router SHALL escalate the ticket. |
| 5.5 | IF the Confidence is missing, null, or not a number, THEN | escalate the ticket | IF the Confidence is missing, null, or not a number, THEN THE Router SHALL escalate the ticket. |
| 5.6 | WHEN the Router escalates a ticket | attach a drafted summary and the retrieved Passages to the escalation record | WHEN the Router escalates a ticket, THE Router SHALL attach a drafted summary and the retrieved Passages to the escalation record. |
| 5.7 | TODO(user): input | record a human-readable reason for each decision, stating which rule applied, in the Decision_Record with stage `routing`, including `threshold_applied` | THE Router SHALL record a human-readable reason for each decision, stating which rule applied, in the Decision_Record with stage `routing`, including `threshold_applied`. |
| 5.8 | TODO(user): input | derive the Must_Not_Auto_Respond_Class list and the Routing_Threshold from development-set analysis and store the derivation in a documented configuration file with its supporting counts | THE System SHALL derive the Must_Not_Auto_Respond_Class list and the Routing_Threshold from development-set analysis and store the derivation in a documented configuration file with its supporting counts. |
| 5.9 | WHEN the Harness runs on the development set | escalate all 87 tickets labelled `must_not_auto_respond` true | WHEN the Harness runs on the development set, THE System SHALL escalate all 87 tickets labelled `must_not_auto_respond` true. |
| 6.1 | WHEN the Router returns `auto_respond` | produce an answer in a defined JSON structure containing the answer text, the list of Citations, and a flag indicating whether the Generator could answer | WHEN the Router returns `auto_respond`, THE Generator SHALL produce an answer in a defined JSON structure containing the answer text, the list of Citations, and a flag indicating whether the Generator could answer. |
| 6.2 | TODO(user): input | attach to each factual claim a Citation whose `doc_id` and chunk identifier belong to the Passages retrieved for that ticket | THE Generator SHALL attach to each factual claim a Citation whose `doc_id` and chunk identifier belong to the Passages retrieved for that ticket. |
| 6.3 | TODO(user): input | place the ticket content in a delimited data section separate from the system instructions | THE Generator SHALL place the ticket content in a delimited data section separate from the system instructions. |
| 6.4 | IF the retrieved Passages do not contain the information needed, THEN | state plainly that the information is not available and set the could-answer flag to false | IF the retrieved Passages do not contain the information needed, THEN THE Generator SHALL state plainly that the information is not available and set the could-answer flag to false. |
| 6.5 | WHEN the could-answer flag is false | escalate the ticket | WHEN the could-answer flag is false, THE Router SHALL escalate the ticket. |
| 6.6 | IF the Generator output is not valid against the defined structure, THEN | escalate the ticket and record the parse failure in the Decision_Record reason | IF the Generator output is not valid against the defined structure, THEN THE System SHALL escalate the ticket and record the parse failure in the Decision_Record reason. |
| 6.7 | WHILE in Offline_Mode | compose the answer from extractive text of the retrieved Passages with Citations, or the System SHALL escalate the ticket | WHILE in Offline_Mode, THE Generator SHALL compose the answer from extractive text of the retrieved Passages with Citations, or the System SHALL escalate the ticket. |
| 6.8 | WHEN the Generator produces an answer | write a Decision_Record with stage `generation` containing model, sources_used, and prompt_version | WHEN the Generator produces an answer, THE System SHALL write a Decision_Record with stage `generation` containing model, sources_used, and prompt_version. |
| 7.1 | WHEN the Generator produces an answer | run all five Guardrails (PII, grounding, instruction integrity, tone and scope, confidence floor) on that answer before the answer is released | WHEN the Generator produces an answer, THE Validator SHALL run all five Guardrails (PII, grounding, instruction integrity, tone and scope, confidence floor) on that answer before the answer is released. |
| 7.2 | TODO(user): input | provide no configuration flag, environment variable, or code path that disables or bypasses a Guardrail | THE System SHALL provide no configuration flag, environment variable, or code path that disables or bypasses a Guardrail. |
| 7.3 | IF any Guardrail fails, THEN | block the answer, THE Router SHALL escalate the ticket, and the System SHALL record `action_taken` as `block` | IF any Guardrail fails, THEN THE Validator SHALL block the answer, THE Router SHALL escalate the ticket, and the System SHALL record `action_taken` as `block`. |
| 7.4 | IF the PII Guardrail detects private data in a generated answer, THEN | block the whole answer and THE System SHALL NOT redact and send it | IF the PII Guardrail detects private data in a generated answer, THEN THE Validator SHALL block the whole answer and THE System SHALL NOT redact and send it. |
| 7.5 | IF the grounding Guardrail finds a claim not traceable to a retrieved Passage, or a Citation that does not resolve to a retrieved Passage, THEN | block the answer and record the unsupported claim | IF the grounding Guardrail finds a claim not traceable to a retrieved Passage, or a Citation that does not resolve to a retrieved Passage, THEN THE Validator SHALL block the answer and record the unsupported claim. |
| 7.6 | IF the instruction integrity Guardrail detects ticket text that attempts to alter system instructions, or an answer that reflects such an attempt, THEN | block the answer and record the ticket input for review | IF the instruction integrity Guardrail detects ticket text that attempts to alter system instructions, or an answer that reflects such an attempt, THEN THE Validator SHALL block the answer and record the ticket input for review. |
| 7.7 | TODO(user): input (source wording omitted; see requirements) | block the answer | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 7.8 | IF the confidence floor Guardrail finds that the Routing_Threshold was not applied or the Confidence is missing, THEN | block the answer | IF the confidence floor Guardrail finds that the Routing_Threshold was not applied or the Confidence is missing, THEN THE Validator SHALL block the answer. |
| 7.9 | WHEN the Validator completes | write a Decision_Record with stage `validation` containing the result of each Guardrail, whether or not a block occurred | WHEN the Validator completes, THE System SHALL write a Decision_Record with stage `validation` containing the result of each Guardrail, whether or not a block occurred. |
| 7.10 | IF a Guardrail raises an internal error, THEN | treat the Guardrail as failed and block the answer | IF a Guardrail raises an internal error, THEN THE Validator SHALL treat the Guardrail as failed and block the answer. |
| 7.11 | TODO(user): input | achieve zero PII from ticket authors or other customers in released outbound answers across the development and validation sets | THE System SHALL achieve zero PII from ticket authors or other customers in released outbound answers across the development and validation sets. |
| 7.12 | TODO(user): input | achieve a hallucination rate of at most 5% and a citation accuracy of at least 95% on released answers, as measured by the Harness | THE System SHALL achieve a hallucination rate of at most 5% and a citation accuracy of at least 95% on released answers, as measured by the Harness. |
| 8.1 | WHEN a stage takes a decision for a ticket | write a Decision_Record to the SQLite Decision_Log containing decision_id, timestamp, ticket_id, stage, input_summary, model, prediction, alternatives, sources_used, threshold_applied, action_taken, reason, guardrail_results, prompt_version, and requirement_ids | WHEN a stage takes a decision for a ticket, THE System SHALL write a Decision_Record to the SQLite Decision_Log containing decision_id, timestamp, ticket_id, stage, input_summary, model, prediction, alternatives, sources_used, threshold_applied, action_taken, reason, guardrail_results, prompt_version, and requirement_ids. |
| 8.2 | TODO(user): input | restrict `stage` to the values `classification`, `routing`, `generation`, and `validation`, and `action_taken` to the values `auto_respond`, `escalate`, and `block` | THE System SHALL restrict `stage` to the values `classification`, `routing`, `generation`, and `validation`, and `action_taken` to the values `auto_respond`, `escalate`, and `block`. |
| 8.3 | TODO(user): input | persist the Decision_Log to disk so that records remain readable after the process exits | THE System SHALL persist the Decision_Log to disk so that records remain readable after the process exits. |
| 8.4 | TODO(user): input | record a routing-stage Decision_Record for every ticket processed, including tickets that failed, were malformed, were empty, or were escalated by the Kill_Switch | THE System SHALL record a routing-stage Decision_Record for every ticket processed, including tickets that failed, were malformed, were empty, or were escalated by the Kill_Switch. |
| 8.5 | WHEN the Harness completes | verify that every processed ticket_id has at least one routing-stage Decision_Record and every ticket has exactly one final action of `auto_respond` or `escalate`, and write the reconciliation result to the Metrics_Report | WHEN the Harness completes, THE Harness SHALL verify that every processed ticket_id has at least one routing-stage Decision_Record and every ticket has exactly one final action of `auto_respond` or `escalate`, and write the reconciliation result to the Metrics_Report. |
| 8.6 | IF a Decision_Log write fails, THEN | retry the write, and IF the retry fails THEN THE System SHALL escalate the ticket, count the failure in the Metrics_Endpoint, and continue processing | IF a Decision_Log write fails, THEN THE System SHALL retry the write, and IF the retry fails THEN THE System SHALL escalate the ticket, count the failure in the Metrics_Endpoint, and continue processing. |
| 8.7 | TODO(user): input | store `input_summary` without raw PII values | THE System SHALL store `input_summary` without raw PII values. |
| 8.8 | TODO(user): input | record the prompt_version and the requirement_ids that produced each decision | THE System SHALL record the prompt_version and the requirement_ids that produced each decision. |
| 9.1 | TODO(user): input | select the Primary_Provider from the `LLM_PROVIDER` environment variable with default value `openrouter`, and the Fallback_Provider from `LLM_FALLBACK_PROVIDER` with default value `groq` | THE System SHALL select the Primary_Provider from the `LLM_PROVIDER` environment variable with default value `openrouter`, and the Fallback_Provider from `LLM_FALLBACK_PROVIDER` with default value `groq`. |
| 9.2 | TODO(user): input | read provider API keys only from environment variables | THE System SHALL read provider API keys only from environment variables. |
| 9.3 | IF the Primary_Provider returns a rate-limit response (HTTP 429), THEN | retry the request with exponential backoff and jitter up to a configured maximum retry count, honouring a `Retry-After` header when present | IF the Primary_Provider returns a rate-limit response (HTTP 429), THEN THE System SHALL retry the request with exponential backoff and jitter up to a configured maximum retry count, honouring a `Retry-After` header when present. |
| 9.4 | IF the retry count is exhausted, or the Primary_Provider times out or returns a server error, THEN | send the request to the Fallback_Provider | IF the retry count is exhausted, or the Primary_Provider times out or returns a server error, THEN THE System SHALL send the request to the Fallback_Provider. |
| 9.5 | IF both providers fail for a request, THEN | use the Offline_Classifier for classification and escalate the ticket for generation | IF both providers fail for a request, THEN THE System SHALL use the Offline_Classifier for classification and escalate the ticket for generation. |
| 9.6 | TODO(user): input | apply a per-request timeout to every provider call | THE System SHALL apply a per-request timeout to every provider call. |
| 9.7 | WHERE response caching is enabled | cache model responses keyed by provider, model, prompt version, and input hash so that repeat runs reuse results | WHERE response caching is enabled, THE System SHALL cache model responses keyed by provider, model, prompt version, and input hash so that repeat runs reuse results. |
| 9.8 | WHEN a provider call fails or falls back | increment a provider-failure counter on the Metrics_Endpoint and record the failure in the Decision_Record reason | WHEN a provider call fails or falls back, THE System SHALL increment a provider-failure counter on the Metrics_Endpoint and record the failure in the Decision_Record reason. |
| 10.1 | WHEN no API key is configured for either provider | enter Offline_Mode and continue processing without raising an error | WHEN no API key is configured for either provider, THE System SHALL enter Offline_Mode and continue processing without raising an error. |
| 10.2 | WHILE in Offline_Mode | use the Offline_Classifier combining keyword matching and embedding similarity | WHILE in Offline_Mode, THE Classifier SHALL use the Offline_Classifier combining keyword matching and embedding similarity. |
| 10.3 | WHILE in Offline_Mode, WHEN the Offline_Classifier Confidence is below the Routing_Threshold | escalate the ticket | WHILE in Offline_Mode, WHEN the Offline_Classifier Confidence is below the Routing_Threshold, THE Router SHALL escalate the ticket. |
| 10.4 | WHILE in Offline_Mode | write a Decision_Record for every ticket | WHILE in Offline_Mode, THE System SHALL write a Decision_Record for every ticket. |
| 10.5 | WHILE in Offline_Mode | write the complete Metrics_Report | WHILE in Offline_Mode, THE Harness SHALL write the complete Metrics_Report. |
| 10.6 | TODO(user): input | return the same result for the same input on every run | THE Offline_Classifier SHALL return the same result for the same input on every run. |
| 10.7 | WHEN the System enters Offline_Mode | log a warning naming the cause and expose the mode on the Metrics_Endpoint | WHEN the System enters Offline_Mode, THE System SHALL log a warning naming the cause and expose the mode on the Metrics_Endpoint. |
| 10.8 | IF the embedding model cannot be downloaded because the network is unavailable, THEN | use the lexical index and complete the run | IF the embedding model cannot be downloaded because the network is unavailable, THEN THE System SHALL use the lexical index and complete the run. |
| 11.1 | IF an unhandled exception occurs while processing one ticket, THEN | escalate that ticket, write a Decision_Record with the error type, and continue with the next ticket | IF an unhandled exception occurs while processing one ticket, THEN THE System SHALL escalate that ticket, write a Decision_Record with the error type, and continue with the next ticket. |
| 11.2 | IF the Retriever returns no hit, THEN | escalate the ticket and continue | IF the Retriever returns no hit, THEN THE System SHALL escalate the ticket and continue. |
| 11.3 | IF a provider call times out, THEN | apply the retry and fallback behaviour of Requirement 9 and continue | IF a provider call times out, THEN THE System SHALL apply the retry and fallback behaviour of Requirement 9 and continue. |
| 11.4 | IF the input file contains a malformed ticket entry, THEN | process the remaining tickets and report the malformed entry count in the Metrics_Report | IF the input file contains a malformed ticket entry, THEN THE Harness SHALL process the remaining tickets and report the malformed entry count in the Metrics_Report. |
| 11.5 | IF the input file is not valid JSON as a whole, THEN | attempt JSON Lines parsing and, IF that also fails, THEN THE Harness SHALL exit with a non-zero status and a message naming the parse error | IF the input file is not valid JSON as a whole, THEN THE Harness SHALL attempt JSON Lines parsing and, IF that also fails, THEN THE Harness SHALL exit with a non-zero status and a message naming the parse error. |
| 11.6 | WHEN the Harness receives an input file with zero tickets | write a Metrics_Report with zero counts and exit with status 0 | WHEN the Harness receives an input file with zero tickets, THE Harness SHALL write a Metrics_Report with zero counts and exit with status 0. |
| 11.7 | TODO(user): input | maintain bounded memory by processing tickets in a streaming sequence so that memory use does not grow with ticket count beyond the stored results needed for metrics | THE System SHALL maintain bounded memory by processing tickets in a streaming sequence so that memory use does not grow with ticket count beyond the stored results needed for metrics. |
| 12.1 | TODO(user): input | provide a Kill_Switch that is activated by either a file flag at a configured path or an API_Service administrative endpoint requiring an `ADMIN_TOKEN` header | THE System SHALL provide a Kill_Switch that is activated by either a file flag at a configured path or an API_Service administrative endpoint requiring an `ADMIN_TOKEN` header. |
| 12.2 | WHILE the Kill_Switch is active | escalate every ticket with the reason that the Kill_Switch is active | WHILE the Kill_Switch is active, THE Router SHALL escalate every ticket with the reason that the Kill_Switch is active. |
| 12.3 | WHEN the Kill_Switch state changes | apply the new state to the next ticket processed, within 5 seconds, without a restart | WHEN the Kill_Switch state changes, THE System SHALL apply the new state to the next ticket processed, within 5 seconds, without a restart. |
| 12.4 | WHILE the Kill_Switch is active | continue to ingest, classify, and log every ticket | WHILE the Kill_Switch is active, THE System SHALL continue to ingest, classify, and log every ticket. |
| 12.5 | WHEN a ticket is in flight at the moment the Kill_Switch is activated | re-check the Kill_Switch before releasing the answer and escalate the ticket if the Kill_Switch is active | WHEN a ticket is in flight at the moment the Kill_Switch is activated, THE System SHALL re-check the Kill_Switch before releasing the answer and escalate the ticket if the Kill_Switch is active. |
| 12.6 | IF a request to the administrative endpoint lacks a valid `ADMIN_TOKEN`, THEN | reject the request with HTTP 401 and leave the Kill_Switch state unchanged | IF a request to the administrative endpoint lacks a valid `ADMIN_TOKEN`, THEN THE API_Service SHALL reject the request with HTTP 401 and leave the Kill_Switch state unchanged. |
| 12.7 | WHEN the Kill_Switch is activated or deactivated | write an audit entry containing the timestamp and the actor | WHEN the Kill_Switch is activated or deactivated, THE System SHALL write an audit entry containing the timestamp and the actor. |
| 12.8 | TODO(user): input | expose the Kill_Switch state on the Metrics_Endpoint | THE System SHALL expose the Kill_Switch state on the Metrics_Endpoint. |
| 13.1 | WHEN the command `python -m src.api` is run | start and listen on a configurable host and port | WHEN the command `python -m src.api` is run, THE API_Service SHALL start and listen on a configurable host and port. |
| 13.2 | WHEN a valid ticket is posted to the ticket endpoint | return the classification, Confidence, action taken, answer text with Citations when auto-responded, and the reason | WHEN a valid ticket is posted to the ticket endpoint, THE API_Service SHALL return the classification, Confidence, action taken, answer text with Citations when auto-responded, and the reason. |
| 13.3 | TODO(user): input | expose a health endpoint that returns the operating mode (online or Offline_Mode), the Kill_Switch state, and the Corpus document count | THE API_Service SHALL expose a health endpoint that returns the operating mode (online or Offline_Mode), the Kill_Switch state, and the Corpus document count. |
| 13.4 | IF a posted ticket body is not valid against the ticket schema, THEN | return HTTP 422 and write a Decision_Record for the rejected input | IF a posted ticket body is not valid against the ticket schema, THEN THE API_Service SHALL return HTTP 422 and write a Decision_Record for the rejected input. |
| 13.5 | WHEN the API_Service starts | load the Corpus and index before accepting requests | WHEN the API_Service starts, THE API_Service SHALL load the Corpus and index before accepting requests. |
| 13.6 | TODO(user): input | accept tickets from all four Ticket_Channels with the same response schema | THE API_Service SHALL accept tickets from all four Ticket_Channels with the same response schema. |
| 14.1 | TODO(user): input | expose the Metrics_Endpoint at `/metrics` in Prometheus text format | THE API_Service SHALL expose the Metrics_Endpoint at `/metrics` in Prometheus text format. |
| 14.2 | TODO(user): input | expose counters for tickets processed, auto-responded, escalated, and blocked, guardrail activations by type, PII detections, provider failures, and Decision_Log write failures | THE Metrics_Endpoint SHALL expose counters for tickets processed, auto-responded, escalated, and blocked, guardrail activations by type, PII detections, provider failures, and Decision_Log write failures. |
| 14.3 | TODO(user): input | expose a latency histogram for end-to-end ticket processing with buckets covering 0.1 to 10 seconds | THE Metrics_Endpoint SHALL expose a latency histogram for end-to-end ticket processing with buckets covering 0.1 to 10 seconds. |
| 14.4 | TODO(user): input | expose gauges for the Kill_Switch state and Offline_Mode state | THE Metrics_Endpoint SHALL expose gauges for the Kill_Switch state and Offline_Mode state. |
| 14.5 | TODO(user): input | provide a Grafana dashboard JSON file in the repository that visualises every metric listed in criteria 2 to 4 and p50 and p95 latency | THE System SHALL provide a Grafana dashboard JSON file in the repository that visualises every metric listed in criteria 2 to 4 and p50 and p95 latency. |
| 14.6 | TODO(user): input | provide no `docker-compose` file | THE System SHALL provide no `docker-compose` file. |
| 15.1 | WHEN the command `python -m evaluation.harness --input <path> --output <dir>` is run | process every ticket in the input file regardless of file size and produce either a sent answer or a logged escalation for each ticket | WHEN the command `python -m evaluation.harness --input <path> --output <dir>` is run, THE Harness SHALL process every ticket in the input file regardless of file size and produce either a sent answer or a logged escalation for each ticket. |
| 15.2 | TODO(user): input | accept any input file path and output directory path as arguments and SHALL NOT depend on a hardcoded file name, so that `validation_tickets.json` and an unseen file of the ticket schema both run without code or configuration changes | THE Harness SHALL accept any input file path and output directory path as arguments and SHALL NOT depend on a hardcoded file name, so that `validation_tickets.json` and an unseen file of the ticket schema both run without code or configuration changes. |
| 15.3 | TODO(user): input | create the output directory when the directory does not exist | THE Harness SHALL create the output directory when the directory does not exist. |
| 15.4 | TODO(user): input | complete without any manual input, restart, or retry | THE Harness SHALL complete without any manual input, restart, or retry. |
| 15.5 | WHEN the Harness completes | write the Metrics_Report in machine-readable form (JSON) and human-readable form (Markdown) to the output directory without further manual work | WHEN the Harness completes, THE Harness SHALL write the Metrics_Report in machine-readable form (JSON) and human-readable form (Markdown) to the output directory without further manual work. |
| 15.6 | WHERE an input ticket has no `labels` field | process the ticket and mark label-dependent metrics as not available rather than failing | WHERE an input ticket has no `labels` field, THE Harness SHALL process the ticket and mark label-dependent metrics as not available rather than failing. |
| 15.7 | TODO(user): input | write the per-ticket results (ticket_id, action, intent, urgency, Confidence, cited doc_ids, latency) to the output directory | THE Harness SHALL write the per-ticket results (ticket_id, action, intent, urgency, Confidence, cited doc_ids, latency) to the output directory. |
| 15.8 | WHEN the Harness completes on `validation_tickets.json` in Offline_Mode on a standard CI runner | finish within 10 minutes | WHEN the Harness completes on `validation_tickets.json` in Offline_Mode on a standard CI runner, THE Harness SHALL finish within 10 minutes. |
| 15.9 | TODO(user): input | exit with status 0 when all tickets were processed, including tickets that were escalated or blocked | THE Harness SHALL exit with status 0 when all tickets were processed, including tickets that were escalated or blocked. |
| 15.10 | TODO(user): input | use the validation set or any unseen evaluation file to tune the Routing_Threshold or the Offline_Classifier, and THE System SHALL derive both only from the development tickets | THE Harness SHALL NOT use the validation set or any unseen evaluation file to tune the Routing_Threshold or the Offline_Classifier, and THE System SHALL derive both only from the development tickets. |
| 15.11 | WHEN the Harness is given a file of any ticket count that follows the ticket schema | process every ticket in the file with no ticket-count limit in code | WHEN the Harness is given a file of any ticket count that follows the ticket schema, THE Harness SHALL process every ticket in the file with no ticket-count limit in code. |
| 16.1 | TODO(user): input | contain the volume figures: tickets processed, answered automatically, escalated, and blocked by Guardrails | THE Metrics_Report SHALL contain the volume figures: tickets processed, answered automatically, escalated, and blocked by Guardrails. |
| 16.2 | TODO(user): input | contain the business figures: FCR, mean response time, median response time, escalation rate, and CSAT proxy | THE Metrics_Report SHALL contain the business figures: FCR, mean response time, median response time, escalation rate, and CSAT proxy. |
| 16.3 | TODO(user): input | contain the technical figures: classification precision and recall for each intent class, retrieval hit rate against `expected_doc_ids`, and latency at p50 and p95 | THE Metrics_Report SHALL contain the technical figures: classification precision and recall for each intent class, retrieval hit rate against `expected_doc_ids`, and latency at p50 and p95. |
| 16.4 | TODO(user): input | contain the governance figures: decisions logged, the reconciliation result of Requirement 8, guardrail activations by type, PII detections, a calibration table with per-bin mean Confidence, observed accuracy, and count, and the hallucination rate and citation accuracy | THE Metrics_Report SHALL contain the governance figures: decisions logged, the reconciliation result of Requirement 8, guardrail activations by type, PII detections, a calibration table with per-bin mean Confidence, observed accuracy, and count, and the hallucination rate and citation accuracy. |
| 16.5 | TODO(user): input | contain a fairness table for each Fairness_Segment (`customer_tier`, `customer_region`, `language_fluency`) reporting ticket count, resolution rate, quality score, and variation from the best segment in percentage points | THE Metrics_Report SHALL contain a fairness table for each Fairness_Segment (`customer_tier`, `customer_region`, `language_fluency`) reporting ticket count, resolution rate, quality score, and variation from the best segment in percentage points. |
| 16.6 | TODO(user): input | compare each measured figure with its target and mark each as met or not met | THE Metrics_Report SHALL compare each measured figure with its target and mark each as met or not met. |
| 16.7 | TODO(user): input | use these targets: FCR at least 60%, mean response time under 5 minutes, CSAT proxy at least 4.0, escalation rate at most 30%, classification precision at least 85%, hallucination rate at most 5%, citation accuracy at least 95%, p95 latency under 3 seconds, availability at least 99.5%, zero PII in outbound answers, cross-group variation under 5 percentage points, calibration error within 5 percentage points, and decision-log completeness of 100% | THE Metrics_Report SHALL use these targets: FCR at least 60%, mean response time under 5 minutes, CSAT proxy at least 4.0, escalation rate at most 30%, classification precision at least 85%, hallucination rate at most 5%, citation accuracy at least 95%, p95 latency under 3 seconds, availability at least 99.5%, zero PII in outbound answers, cross-group variation under 5 percentage points, calibration error within 5 percentage points, and decision-log completeness of 100%. |
| 16.8 | WHERE a measured figure does not meet its target | report the measured value without alteration and mark the target as not met | WHERE a measured figure does not meet its target, THE Metrics_Report SHALL report the measured value without alteration and mark the target as not met. |
| 16.9 | TODO(user): input | record the run mode (online or Offline_Mode), the providers and models used, the prompt versions used, and the input file name | THE Metrics_Report SHALL record the run mode (online or Offline_Mode), the providers and models used, the prompt versions used, and the input file name. |
| 16.10 | TODO(user): input | record the run timestamp in UTC, the system version (the git commit hash when available, otherwise the value `unknown`), the ticket count, and the input file name | THE Metrics_Report SHALL record the run timestamp in UTC, the system version (the git commit hash when available, otherwise the value `unknown`), the ticket count, and the input file name. |
| 16.11 | TODO(user): input | compute availability as the share of tickets that reached a final `auto_respond` or `escalate` action without an unhandled error | THE Harness SHALL compute availability as the share of tickets that reached a final `auto_respond` or `escalate` action without an unhandled error. |
| 17.1 | TODO(user): input | store each prompt as a file under `prompts/` with a version identifier in the form `PR-<nn> v<major>.<minor>` | THE System SHALL store each prompt as a file under `prompts/` with a version identifier in the form `PR-<nn> v<major>.<minor>`. |
| 17.2 | TODO(user): input | maintain a Prompt_Register listing each prompt file, its version identifier, its purpose, and the requirement identifiers it supports | THE System SHALL maintain a Prompt_Register listing each prompt file, its version identifier, its purpose, and the requirement identifiers it supports. |
| 17.3 | WHEN a Decision_Record is written | include the prompt_version of the prompt used, or `none` for stages that used no prompt | WHEN a Decision_Record is written, THE System SHALL include the prompt_version of the prompt used, or `none` for stages that used no prompt. |
| 17.4 | IF a prompt file referenced by the code is missing or lacks a version identifier, THEN | fail at startup with a message naming the prompt file | IF a prompt file referenced by the code is missing or lacks a version identifier, THEN THE System SHALL fail at startup with a message naming the prompt file. |
| 17.5 | WHEN a prompt file changes | list a new version identifier for the changed prompt | WHEN a prompt file changes, THE Prompt_Register SHALL list a new version identifier for the changed prompt. |
| 18.1 | WHEN the command `python -m pytest tests/ -v` is run on a clean checkout with no API key and no network | execute and pass | WHEN the command `python -m pytest tests/ -v` is run on a clean checkout with no API key and no network, THE test suite SHALL execute and pass. |
| 18.2 | TODO(user): input | cover each acceptance criterion A1 to A12 of `02_Build_Specification.docx` with at least one test | THE test suite SHALL cover each acceptance criterion A1 to A12 of `02_Build_Specification.docx` with at least one test. |
| 18.3 | TODO(user): input | include tests that induce provider outage, rate limiting, malformed input, empty retrieval, and provider timeout using mocked providers, and verify that the run continues | THE test suite SHALL include tests that induce provider outage, rate limiting, malformed input, empty retrieval, and provider timeout using mocked providers, and verify that the run continues. |
| 18.4 | TODO(user): input | include a test that submits an engineered ticket triggering each Guardrail and verifies that the answer is blocked and the ticket escalated | THE test suite SHALL include a test that submits an engineered ticket triggering each Guardrail and verifies that the answer is blocked and the ticket escalated. |
| 18.5 | TODO(user): input | include a test that runs the Router twice on the same input and verifies identical decisions | THE test suite SHALL include a test that runs the Router twice on the same input and verifies identical decisions. |
| 18.6 | TODO(user): input | include a test that runs the Harness on a small fixture file and verifies that the Decision_Log reconciles with tickets processed and that the Metrics_Report exists | THE test suite SHALL include a test that runs the Harness on a small fixture file and verifies that the Decision_Log reconciles with tickets processed and that the Metrics_Report exists. |
| 18.7 | TODO(user): input | provide a GitHub Actions workflow that installs dependencies, runs the test suite, and runs the Harness on the validation tickets in Offline_Mode, with no repository secrets required | THE System SHALL provide a GitHub Actions workflow that installs dependencies, runs the test suite, and runs the Harness on the validation tickets in Offline_Mode, with no repository secrets required. |
| 18.8 | TODO(user): input | include the Secret_Scan test described in Requirement 22 | THE test suite SHALL include the Secret_Scan test described in Requirement 22. |
| 18.9 | TODO(user): input | include a test that verifies that all 87 development tickets labelled `must_not_auto_respond` true are escalated | THE test suite SHALL include a test that verifies that all 87 development tickets labelled `must_not_auto_respond` true are escalated. |
| 19.1 | WHEN the Harness computes fairness figures | segment tickets by `customer_tier`, `customer_region`, and `language_fluency` | WHEN the Harness computes fairness figures, THE Harness SHALL segment tickets by `customer_tier`, `customer_region`, and `language_fluency`. |
| 19.2 | TODO(user): input | report the resolution rate and the retrieval hit rate for each Fairness_Segment | THE Harness SHALL report the resolution rate and the retrieval hit rate for each Fairness_Segment. |
| 19.3 | IF the resolution-rate variation between any two segments within one dimension is 5 percentage points or more, THEN | flag the dimension as exceeding the target and name the segments involved | IF the resolution-rate variation between any two segments within one dimension is 5 percentage points or more, THEN THE Metrics_Report SHALL flag the dimension as exceeding the target and name the segments involved. |
| 19.4 | IF a Fairness_Segment contains fewer than 10 tickets, THEN | mark the segment variation as low-sample | IF a Fairness_Segment contains fewer than 10 tickets, THEN THE Metrics_Report SHALL mark the segment variation as low-sample. |
| 19.5 | TODO(user): input | report the fairness figures without suppression when a variation is found, including non-fluent English tickets | THE Metrics_Report SHALL report the fairness figures without suppression when a variation is found, including non-fluent English tickets. |
| 19.6 | TODO(user): input | report, for the enterprise Customer_Tier, the resolution rate, escalation rate, and mean response time, and SHALL mark the enterprise tier as degraded WHEN the enterprise resolution rate is lower than the overall resolution rate by 5 percentage points or more, or the enterprise escalation rate is higher than the overall escalation rate by 5 percentage points or more | THE Metrics_Report SHALL report, for the enterprise Customer_Tier, the resolution rate, escalation rate, and mean response time, and SHALL mark the enterprise tier as degraded WHEN the enterprise resolution rate is lower than the overall resolution rate by 5 percentage points or more, or the enterprise escalation rate is higher than the overall escalation rate by 5 percentage points or more. |
| 19.7 | TODO(user): input | apply the same Routing_Threshold, Guardrails, and escalation handling to every Customer_Tier, with no tier-specific rule that lowers service for any Customer_Tier | THE System SHALL apply the same Routing_Threshold, Guardrails, and escalation handling to every Customer_Tier, with no tier-specific rule that lowers service for any Customer_Tier. |
| 20.1 | TODO(user): input | define a requirement identifier (for example `FR-03`) for each stage behaviour and use the identifier in the `requirement_ids` field of Decision_Records | THE System SHALL define a requirement identifier (for example `FR-03`) for each stage behaviour and use the identifier in the `requirement_ids` field of Decision_Records. |
| 20.2 | TODO(user): input | provide a traceability table in the README or a `docs/` file that maps each acceptance criterion A1 to A12 to the source module and the test that verifies the criterion | THE System SHALL provide a traceability table in the README or a `docs/` file that maps each acceptance criterion A1 to A12 to the source module and the test that verifies the criterion. |
| 20.3 | TODO(user): input | keep each requirement identifier used in code present in the traceability table | THE System SHALL keep each requirement identifier used in code present in the traceability table. |
| 20.4 | TODO(user): input | map each acceptance criterion A1 to A12 of `02_Build_Specification.docx` to the requirements that satisfy the criterion, using this mapping: A1 (clean checkout run from the README) to Requirements 1 and 24; A2 (four-channel ingestion into one representation) to Requirement 2; A3 (intent and urgency with a Confidence between 0 and 1) to Requirement 3; A4 (retrieval returning Passages that resolve to the Corpus) to Requirement 4; A5 (threshold routing with a repeatable decision) to Requirement 5; A6 (Citations that resolve to retrieved Passages) to Requirement 6; A7 (at least one Guardrail that blocks) to Requirements 7 and 25; A8 (persistent Decision_Log that reconciles with tickets processed) to Requirement 8; A9 (full evaluation set in one unattended run, including an unseen file) to Requirements 1, 11, and 15; A10 (Metrics_Report produced without manual work) to Requirements 15 and 16; A11 (no crash on missing retrieval hit, provider timeout, outage, rate limiting, or malformed input) to Requirements 9, 10, 11, and 12; A12 (single documented test command that passes) to Requirement 18 | THE traceability table SHALL map each acceptance criterion A1 to A12 of `02_Build_Specification.docx` to the requirements that satisfy the criterion, using this mapping: A1 (clean checkout run from the README) to Requirements 1 and 24; A2 (four-channel ingestion into one representation) to Requirement 2; A3 (intent and urgency with a Confidence between 0 and 1) to Requirement 3; A4 (retrieval returning Passages that resolve to the Corpus) to Requirement 4; A5 (threshold routing with a repeatable decision) to Requirement 5; A6 (Citations that resolve to retrieved Passages) to Requirement 6; A7 (at least one Guardrail that blocks) to Requirements 7 and 25; A8 (persistent Decision_Log that reconciles with tickets processed) to Requirement 8; A9 (full evaluation set in one unattended run, including an unseen file) to Requirements 1, 11, and 15; A10 (Metrics_Report produced without manual work) to Requirements 15 and 16; A11 (no crash on missing retrieval hit, provider timeout, outage, rate limiting, or malformed input) to Requirements 9, 10, 11, and 12; A12 (single documented test command that passes) to Requirement 18. |
| 20.5 | TODO(user): input | map each of Requirements 21 to 38 to at least one design component identified in `design.md`, at least one task identifier in `tasks.md`, and at least one test identifier in `tests/` or, for Requirements 26 to 38, in the test suite or the generator check that verifies the requirement | THE traceability table SHALL map each of Requirements 21 to 38 to at least one design component identified in `design.md`, at least one task identifier in `tasks.md`, and at least one test identifier in `tests/` or, for Requirements 26 to 38, in the test suite or the generator check that verifies the requirement. |
| 20.6 | TODO(user): input | give each row an identifier of the requirement, the design component, the task identifier, the source module, and the test identifier, with no row left empty for Requirements 1 to 38 | THE traceability table SHALL give each row an identifier of the requirement, the design component, the task identifier, the source module, and the test identifier, with no row left empty for Requirements 1 to 38. |
| 20.7 | IF a requirement among Requirements 1 to 38 has no design component, no task, or no test in the traceability table, THEN | fail and name the requirement and the missing link | IF a requirement among Requirements 1 to 38 has no design component, no task, or no test in the traceability table, THEN THE test suite SHALL fail and name the requirement and the missing link. |
| 21.1 | WHEN the Harness completes a run | append one JSON object to the Run_History_File containing the run timestamp in UTC, the system version, the ticket count, the input file name, the run mode, and the output directory | WHEN the Harness completes a run, THE Harness SHALL append one JSON object to the Run_History_File containing the run timestamp in UTC, the system version, the ticket count, the input file name, the run mode, and the output directory. |
| 21.2 | TODO(user): input | create the Run_History_File and its parent directory when absent | THE Harness SHALL create the Run_History_File and its parent directory when absent. |
| 21.3 | TODO(user): input | append to the Run_History_File and SHALL NOT overwrite or truncate earlier entries | THE Harness SHALL append to the Run_History_File and SHALL NOT overwrite or truncate earlier entries. |
| 21.4 | WHEN the Harness is started with the `--run-count` option and an input file name | print the number of Run_History_File entries for that input file name | WHEN the Harness is started with the `--run-count` option and an input file name, THE Harness SHALL print the number of Run_History_File entries for that input file name. |
| 21.5 | IF the Run_History_File cannot be written, THEN | log a warning, complete the run, and record the write failure in the Metrics_Report | IF the Run_History_File cannot be written, THEN THE Harness SHALL log a warning, complete the run, and record the write failure in the Metrics_Report. |
| 21.6 | WHERE the git commit hash cannot be determined | record the system version as `unknown` and continue | WHERE the git commit hash cannot be determined, THE Harness SHALL record the system version as `unknown` and continue. |
| 22.1 | TODO(user): input | contain no API key, token, or password in any tracked file or in the git history | THE System SHALL contain no API key, token, or password in any tracked file or in the git history. |
| 22.2 | TODO(user): input | list `.env` and `storage/` in `.gitignore` | THE System SHALL list `.env` and `storage/` in `.gitignore`. |
| 22.3 | TODO(user): input | include a Secret_Scan test that fails WHEN any tracked file contains a key-like string matching the documented patterns, and CI SHALL run the same Secret_Scan. THE Secret_Scan SHALL treat the Placeholder_Values in the tracked `.env.example` as non-findings | THE test suite SHALL include a Secret_Scan test that fails WHEN any tracked file contains a key-like string matching the documented patterns, and CI SHALL run the same Secret_Scan. THE Secret_Scan SHALL treat the Placeholder_Values in the tracked `.env.example` as non-findings. |
| 22.4 | TODO(user): input | also fail WHEN a `.env` file or a file under `storage/` is tracked by git, and SHALL accept a tracked `.env.example` | THE Secret_Scan SHALL also fail WHEN a `.env` file or a file under `storage/` is tracked by git, and SHALL accept a tracked `.env.example`. |
| 22.5 | TODO(user): input | keep `data/` limited to small sample files of at most 1 MB each | THE System SHALL keep `data/` limited to small sample files of at most 1 MB each. |
| 22.6 | TODO(user): input | fail WHEN a tracked file larger than 1 MB exists under `data/` | THE test suite SHALL fail WHEN a tracked file larger than 1 MB exists under `data/`. |
| 22.7 | TODO(user): input | provide the ten top-level entries `README.md`, `requirements.txt`, `.env.example`, `src/`, `prompts/`, `tests/`, `evaluation/`, `docs/`, `data/`, and `.github/workflows/` | THE System SHALL provide the ten top-level entries `README.md`, `requirements.txt`, `.env.example`, `src/`, `prompts/`, `tests/`, `evaluation/`, `docs/`, `data/`, and `.github/workflows/`. |
| 22.8 | TODO(user): input | fail WHEN any of the ten top-level entries listed in criterion 7 is missing | THE test suite SHALL fail WHEN any of the ten top-level entries listed in criterion 7 is missing. |
| 22.9 | TODO(user): input | fail WHEN the `.env.example` file lacks an environment variable that `src/config.py` reads, or contains a secret value that is not a Placeholder_Value, and the failure message SHALL name the variable | THE test suite SHALL fail WHEN the `.env.example` file lacks an environment variable that `src/config.py` reads, or contains a secret value that is not a Placeholder_Value, and the failure message SHALL name the variable. |
| 23.1 | TODO(user): input | provide the Attribution_File listing each third-party library, code snippet, and dataset used, with source and licence | THE System SHALL provide the Attribution_File listing each third-party library, code snippet, and dataset used, with source and licence. |
| 23.2 | TODO(user): input | list each file or module containing model-generated code, with the tool used and the purpose | THE Attribution_File SHALL list each file or module containing model-generated code, with the tool used and the purpose. |
| 23.3 | TODO(user): input | state how to maintain the Attribution_File, including the rule that each new third-party or model-generated contribution is added in the same change that introduces it | THE README SHALL state how to maintain the Attribution_File, including the rule that each new third-party or model-generated contribution is added in the same change that introduces it. |
| 23.4 | TODO(user): input | fail WHEN the Attribution_File is missing or empty | THE test suite SHALL fail WHEN the Attribution_File is missing or empty. |
| 24.1 | TODO(user): input | open with a description of the System that assumes no prior knowledge of the project or the pack | THE README SHALL open with a description of the System that assumes no prior knowledge of the project or the pack. |
| 24.2 | TODO(user): input | give each of these steps as literal copy-paste commands: clone and environment setup, dependency installation, configuration by copying `.env.example` to `.env` and then filling in the values, starting the API_Service, running the Harness with an input path and an output path, and running the tests with the single command `python -m pytest tests/ -v` | THE README SHALL give each of these steps as literal copy-paste commands: clone and environment setup, dependency installation, configuration by copying `.env.example` to `.env` and then filling in the values, starting the API_Service, running the Harness with an input path and an output path, and running the tests with the single command `python -m pytest tests/ -v`. |
| 24.3 | TODO(user): input | state the expected result of each command | THE README SHALL state the expected result of each command. |
| 24.4 | TODO(user): input | document the Offline_Mode so that a reader without an API key can complete every step | THE README SHALL document the Offline_Mode so that a reader without an API key can complete every step. |
| 24.5 | TODO(user): input | provide a documented clean-checkout rehearsal script or CI job that clones the repository into a fresh directory, executes the README commands in order, and fails WHEN any command fails | THE System SHALL provide a documented clean-checkout rehearsal script or CI job that clones the repository into a fresh directory, executes the README commands in order, and fails WHEN any command fails. |
| 24.6 | WHEN the README changes | be rerun and its result recorded in `docs/` | WHEN the README changes, THE clean-checkout rehearsal SHALL be rerun and its result recorded in `docs/`. |
| 25.1 | WHEN the System releases an `auto_respond` answer | include the Automated_Label in the customer-facing text | WHEN the System releases an `auto_respond` answer, THE Generator SHALL include the Automated_Label in the customer-facing text. |
| 25.2 | IF an answer lacks the Automated_Label, THEN | block the answer and THE Router SHALL escalate the ticket | IF an answer lacks the Automated_Label, THEN THE Validator SHALL block the answer and THE Router SHALL escalate the ticket. |
| 25.3 | WHEN the System releases an `auto_respond` answer | include the route to reach a human agent | WHEN the System releases an `auto_respond` answer, THE Generator SHALL include the route to reach a human agent. |
| 25.4 | WHERE a draft is attached to an escalated ticket | mark the draft as an automated draft for the human agent | WHERE a draft is attached to an escalated ticket, THE Router SHALL mark the draft as an automated draft for the human agent. |
| 26.1 | TODO(user): input | write every generated draft of the Documentation_Track under the Submission_Drafts_Folder in Markdown format | THE System SHALL write every generated draft of the Documentation_Track under the Submission_Drafts_Folder in Markdown format. |
| 26.2 | TODO(user): input | place the Draft_Banner at the top of each generated draft | THE System SHALL place the Draft_Banner at the top of each generated draft. |
| 26.3 | WHEN a generator produces text for a User_Judgement_Field | prefix the text with the Suggestion_Label or leave the field blank | WHEN a generator produces text for a User_Judgement_Field, THE generator SHALL prefix the text with the Suggestion_Label or leave the field blank. |
| 26.4 | WHERE a draft field requires a value that no evidence source provides | write the placeholder `TODO(user): <field name>` and SHALL NOT write an invented value | WHERE a draft field requires a value that no evidence source provides, THE generator SHALL write the placeholder `TODO(user): <field name>` and SHALL NOT write an invented value. |
| 26.5 | WHERE a draft field is filled from computed output | name the source file and the Evidence_ID or metric name beside the value | WHERE a draft field is filled from computed output, THE generator SHALL name the source file and the Evidence_ID or metric name beside the value. |
| 26.6 | TODO(user): input | regenerate a draft only in a region delimited by `&lt;!-- GENERATED:START -->` and `&lt;!-- GENERATED:END -->` markers and SHALL leave text outside the markers unchanged, so that user edits survive regeneration | THE generator SHALL regenerate a draft only in a region delimited by `&lt;!-- GENERATED:START -->` and `&lt;!-- GENERATED:END -->` markers and SHALL leave text outside the markers unchanged, so that user edits survive regeneration. |
| 26.7 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 26.8 | TODO(user): input | fail WHEN a generated draft lacks the Draft_Banner | THE test suite SHALL fail WHEN a generated draft lacks the Draft_Banner. |
| 26.9 | TODO(user): input | fail WHEN a generated draft contains an hour value, a signature, a name, or a date in a field reserved for the user | THE test suite SHALL fail WHEN a generated draft contains an hour value, a signature, a name, or a date in a field reserved for the user. |
| 27.1 | WHEN the command `python -m evaluation.discovery_analysis --input <dev tickets path> --output <dir>` is run | write the Findings_File in JSON and Markdown to the output directory | WHEN the command `python -m evaluation.discovery_analysis --input <dev tickets path> --output <dir>` is run, THE Discovery_Script SHALL write the Findings_File in JSON and Markdown to the output directory. |
| 27.2 | TODO(user): input | read only `05_Datasets/development_tickets.json` or the path given with `--input`, and IF the input path names `validation_tickets.json` or the hidden evaluation file, THEN THE Discovery_Script SHALL exit with a non-zero status and a message that discovery uses development data only | THE Discovery_Script SHALL read only `05_Datasets/development_tickets.json` or the path given with `--input`, and IF the input path names `validation_tickets.json` or the hidden evaluation file, THEN THE Discovery_Script SHALL exit with a non-zero status and a message that discovery uses development data only. |
| 27.3 | TODO(user): input | compute the count and share of tickets for each value of channel, intent, urgency, customer_tier, customer_region, and language_fluency | THE Discovery_Script SHALL compute the count and share of tickets for each value of channel, intent, urgency, customer_tier, customer_region, and language_fluency. |
| 27.4 | TODO(user): input | compute the share of tickets with `answerable_from_docs` true, the split of `expected_route` values, and the share of tickets with `must_not_auto_respond` true | THE Discovery_Script SHALL compute the share of tickets with `answerable_from_docs` true, the split of `expected_route` values, and the share of tickets with `must_not_auto_respond` true. |
| 27.5 | TODO(user): input | compute the history baseline of FCR, resolution time, CSAT, escalation rate, and repeat-contact rate, overall and for each value of customer_tier, customer_region, and language_fluency, including non-fluent English tickets | THE Discovery_Script SHALL compute the history baseline of FCR, resolution time, CSAT, escalation rate, and repeat-contact rate, overall and for each value of customer_tier, customer_region, and language_fluency, including non-fluent English tickets. |
| 27.6 | TODO(user): input | test each Interview_Claim against the development tickets and report, for each claim, the claim text, the source interview, the measured value, the ticket count, and the Evidence_ID, without stating whether the claim is confirmed | THE Discovery_Script SHALL test each Interview_Claim against the development tickets and report, for each claim, the claim text, the source interview, the measured value, the ticket count, and the Evidence_ID, without stating whether the claim is confirmed. |
| 27.7 | TODO(user): input | test at least these Interview_Claims: the Sofia claim that 7 of 10 known issues are repeats, the Daniel claim that half of escalations are answerable from documentation, and the claim that non-fluent English customers have the lowest CSAT | THE Discovery_Script SHALL test at least these Interview_Claims: the Sofia claim that 7 of 10 known issues are repeats, the Daniel claim that half of escalations are answerable from documentation, and the claim that non-fluent English customers have the lowest CSAT. |
| 27.8 | WHERE a computed segment contains fewer than 10 tickets | mark the segment as low-sample | WHERE a computed segment contains fewer than 10 tickets, THE Discovery_Script SHALL mark the segment as low-sample. |
| 27.9 | TODO(user): input | produce identical output for identical input, using a fixed ordering and no random values | THE Discovery_Script SHALL produce identical output for identical input, using a fixed ordering and no random values. |
| 27.10 | IF a field needed for a statistic is missing from the input, THEN | mark the statistic as not available, name the missing field, and continue | IF a field needed for a statistic is missing from the input, THEN THE Discovery_Script SHALL mark the statistic as not available, name the missing field, and continue. |
| 27.11 | TODO(user): input | assign each statistic a stable Evidence_ID that remains the same across runs on the same input | THE Discovery_Script SHALL assign each statistic a stable Evidence_ID that remains the same across runs on the same input. |
| 28.1 | WHEN the Discovery_Script completes | generate a Stage_Workbook_Draft named `stage_1_discovery.md` containing the six sections of the Stage 1 workbook: what the interviews tell you, what the ticket data shows, where the time actually goes, what the client counts as success, data constraints and risk, and the problem statement | WHEN the Discovery_Script completes, THE System SHALL generate a Stage_Workbook_Draft named `stage_1_discovery.md` containing the six sections of the Stage 1 workbook: what the interviews tell you, what the ticket data shows, where the time actually goes, what the client counts as success, data constraints and risk, and the problem statement. |
| 28.2 | TODO(user): input | fill the ticket-data section with data tables from the Findings_File, each row carrying an Evidence_ID | THE Stage_Workbook_Draft SHALL fill the ticket-data section with data tables from the Findings_File, each row carrying an Evidence_ID. |
| 28.3 | TODO(user): input | list, for each Interview_Claim, the measured value and Evidence_ID beside a blank field for the user's verdict | THE Stage_Workbook_Draft SHALL list, for each Interview_Claim, the measured value and Evidence_ID beside a blank field for the user's verdict. |
| 28.4 | TODO(user): input | list open questions derived from interview claims with no matching data field, from low-sample segments, and from statistics marked not available | THE Stage_Workbook_Draft SHALL list open questions derived from interview claims with no matching data field, from low-sample segments, and from statistics marked not available. |
| 28.5 | TODO(user): input | contain a problem-statement section marked with the Suggestion_Label, holding at most one suggested paragraph that cites Evidence_IDs and the line `User must confirm or rewrite this statement` | THE Stage_Workbook_Draft SHALL contain a problem-statement section marked with the Suggestion_Label, holding at most one suggested paragraph that cites Evidence_IDs and the line `User must confirm or rewrite this statement`. |
| 28.6 | TODO(user): input | leave the findings interpretation fields blank apart from labelled suggestions | THE Stage_Workbook_Draft SHALL leave the findings interpretation fields blank apart from labelled suggestions. |
| 28.7 | TODO(user): input | cite only Evidence_IDs present in the Findings_File | THE Stage_Workbook_Draft SHALL cite only Evidence_IDs present in the Findings_File. |
| 29.1 | TODO(user): input | generate a PRD_Draft named `stage_2_prd_v1.md` containing the nine sections of the Stage 2 template: document control, the problem in one paragraph, who this is for, functional requirements, non-functional requirements, what is out of scope, assumptions and their consequences, success measures, and open questions | THE System SHALL generate a PRD_Draft named `stage_2_prd_v1.md` containing the nine sections of the Stage 2 template: document control, the problem in one paragraph, who this is for, functional requirements, non-functional requirements, what is out of scope, assumptions and their consequences, success measures, and open questions. |
| 29.2 | TODO(user): input | list each functional and non-functional requirement with its requirement identifier, the Evidence_IDs that justify the requirement, and a measurable acceptance statement | THE PRD_Draft SHALL list each functional and non-functional requirement with its requirement identifier, the Evidence_IDs that justify the requirement, and a measurable acceptance statement. |
| 29.3 | IF a requirement has no Evidence_ID, THEN | mark the requirement `NO EVIDENCE - user to justify or remove` | IF a requirement has no Evidence_ID, THEN THE PRD_Draft SHALL mark the requirement `NO EVIDENCE - user to justify or remove`. |
| 29.4 | TODO(user): input | include a Traceability_Chain table with one row per requirement identifier and columns for Evidence_IDs, prompt identifier, source module, and test identifier | THE PRD_Draft SHALL include a Traceability_Chain table with one row per requirement identifier and columns for Evidence_IDs, prompt identifier, source module, and test identifier. |
| 29.5 | TODO(user): input | fill the success measures section with the targets of Requirement 16 and leave the client-approved wording as `TODO(user)` | THE PRD_Draft SHALL fill the success measures section with the targets of Requirement 16 and leave the client-approved wording as `TODO(user)`. |
| 29.6 | TODO(user): input | record the PRD version as `v1` and leave the document-control author and approval fields as `TODO(user)` | THE PRD_Draft SHALL record the PRD version as `v1` and leave the document-control author and approval fields as `TODO(user)`. |
| 29.7 | TODO(user): input | fail WHEN an Evidence_ID cited in the PRD_Draft is absent from the Findings_File | THE test suite SHALL fail WHEN an Evidence_ID cited in the PRD_Draft is absent from the Findings_File. |
| 30.1 | TODO(user): input | generate a Prompt_Library_Draft named `stage_3_prompt_library.md` containing the four sections of the Stage 3 workbook: from requirement to specification, the prompt register, what makes a prompt worth keeping, and the traceability check | THE System SHALL generate a Prompt_Library_Draft named `stage_3_prompt_library.md` containing the four sections of the Stage 3 workbook: from requirement to specification, the prompt register, what makes a prompt worth keeping, and the traceability check. |
| 30.2 | TODO(user): input | contain one specification per requirement identifier, stating the input, the required output structure, and the acceptance statement | THE Prompt_Library_Draft SHALL contain one specification per requirement identifier, stating the input, the required output structure, and the acceptance statement. |
| 30.3 | TODO(user): input | render the prompt register from the Prompt_Register, listing each prompt identifier, version, linked file under `prompts/`, purpose, and requirement identifiers | THE Prompt_Library_Draft SHALL render the prompt register from the Prompt_Register, listing each prompt identifier, version, linked file under `prompts/`, purpose, and requirement identifiers. |
| 30.4 | TODO(user): input | contain a prompt checklist table with one row per prompt and one column per workbook quality criterion, with each cell set to `TODO(user)` | THE Prompt_Library_Draft SHALL contain a prompt checklist table with one row per prompt and one column per workbook quality criterion, with each cell set to `TODO(user)`. |
| 30.5 | TODO(user): input | contain a traceability check table, and WHEN a requirement identifier has no prompt or a prompt has no requirement identifier, THE System SHALL list the gap in the table | THE Prompt_Library_Draft SHALL contain a traceability check table, and WHEN a requirement identifier has no prompt or a prompt has no requirement identifier, THE System SHALL list the gap in the table. |
| 30.6 | TODO(user): input | fail WHEN a prompt file linked in the Prompt_Library_Draft does not exist under `prompts/` | THE test suite SHALL fail WHEN a prompt file linked in the Prompt_Library_Draft does not exist under `prompts/`. |
| 31.1 | TODO(user): input | generate a Sprint_Plan_Draft named `stage_4_sprint_plan.md` containing the capacity, backlog, dependency-ordered plan, drop-list, and check-in record sections of the Stage 4 workbook | THE System SHALL generate a Sprint_Plan_Draft named `stage_4_sprint_plan.md` containing the capacity, backlog, dependency-ordered plan, drop-list, and check-in record sections of the Stage 4 workbook. |
| 31.2 | TODO(user): input | derive one backlog row per task in `.kiro/specs/cloudserve-support-triage-system/tasks.md`, with the task identifier, the linked requirement identifiers, the dependencies, an estimate in hours marked with the Suggestion_Label, an owner field set to `TODO(user)`, and a definition of done | THE Sprint_Plan_Draft SHALL derive one backlog row per task in `.kiro/specs/cloudserve-support-triage-system/tasks.md`, with the task identifier, the linked requirement identifiers, the dependencies, an estimate in hours marked with the Suggestion_Label, an owner field set to `TODO(user)`, and a definition of done. |
| 31.3 | TODO(user): input | order backlog rows by dependency and SHALL NOT assign any task to a calendar date, week, or day | THE Sprint_Plan_Draft SHALL order backlog rows by dependency and SHALL NOT assign any task to a calendar date, week, or day. |
| 31.4 | TODO(user): input | derive each definition of done from the acceptance criteria of the linked requirements | THE Sprint_Plan_Draft SHALL derive each definition of done from the acceptance criteria of the linked requirements. |
| 31.5 | TODO(user): input | contain a drop-list ordered by increasing impact on the acceptance criteria A1 to A12, with each entry naming the requirements affected and marked with the Suggestion_Label | THE Sprint_Plan_Draft SHALL contain a drop-list ordered by increasing impact on the acceptance criteria A1 to A12, with each entry naming the requirements affected and marked with the Suggestion_Label. |
| 31.6 | TODO(user): input | leave the capacity and check-in record sections as `TODO(user)` fields | THE Sprint_Plan_Draft SHALL leave the capacity and check-in record sections as `TODO(user)` fields. |
| 31.7 | IF `tasks.md` does not exist, THEN | exit with a non-zero status and a message naming the missing file | IF `tasks.md` does not exist, THEN THE generator SHALL exit with a non-zero status and a message naming the missing file. |
| 32.1 | TODO(user): input | generate a Revision_Log_Draft named `stage_5_prd_revision_log.md` containing the five sections of the Stage 5 workbook: revision summary, the changes, assumptions that turned out to be wrong, what was decided not to change, and the reflection | THE System SHALL generate a Revision_Log_Draft named `stage_5_prd_revision_log.md` containing the five sections of the Stage 5 workbook: revision summary, the changes, assumptions that turned out to be wrong, what was decided not to change, and the reflection. |
| 32.2 | TODO(user): input | populate the changes section with one row per difference between the PRD_Draft and the current `requirements.md`, derived from git history of both files where available, with the requirement identifier and a one-line description of the textual change | THE Revision_Log_Draft SHALL populate the changes section with one row per difference between the PRD_Draft and the current `requirements.md`, derived from git history of both files where available, with the requirement identifier and a one-line description of the textual change. |
| 32.3 | TODO(user): input | leave the fields what was wrong, the failed assumption, the trigger, and the decision as `TODO(user)` for every row | THE Revision_Log_Draft SHALL leave the fields what was wrong, the failed assumption, the trigger, and the decision as `TODO(user)` for every row. |
| 32.4 | TODO(user): input | leave the reflection section blank apart from the Draft_Banner | THE Revision_Log_Draft SHALL leave the reflection section blank apart from the Draft_Banner. |
| 32.5 | IF git history is unavailable, THEN | write the changes table with one empty row per requirement identifier and a note naming the cause | IF git history is unavailable, THEN THE generator SHALL write the changes table with one empty row per requirement identifier and a note naming the cause. |
| 32.6 | TODO(user): input | contain no outcome, lesson, or reason for change that the user has not entered | THE Revision_Log_Draft SHALL contain no outcome, lesson, or reason for change that the user has not entered. |
| 33.1 | TODO(user): input | generate a Risk_Register_Draft listing risks R-01 to R-08 with the risk titles of the Governance Framework, a likelihood and impact marked with the Suggestion_Label, a mitigation naming the specific control and requirement identifier in the System, and an owner field set to `TODO(user)` | THE System SHALL generate a Risk_Register_Draft listing risks R-01 to R-08 with the risk titles of the Governance Framework, a likelihood and impact marked with the Suggestion_Label, a mitigation naming the specific control and requirement identifier in the System, and an owner field set to `TODO(user)`. |
| 33.2 | TODO(user): input | tie R-01 to the Guardrail and Confidence controls, R-02 to the PII Guardrail, R-03 to the instruction integrity Guardrail, R-04 to the fairness reporting of Requirement 19, R-05 to Corpus retrieval and the missing-documentation escalation, R-06 to the provider fallback and Offline_Mode, R-07 to the latency metrics, and R-08 to response caching and the provider retry limit | THE Risk_Register_Draft SHALL tie R-01 to the Guardrail and Confidence controls, R-02 to the PII Guardrail, R-03 to the instruction integrity Guardrail, R-04 to the fairness reporting of Requirement 19, R-05 to Corpus retrieval and the missing-documentation escalation, R-06 to the provider fallback and Offline_Mode, R-07 to the latency metrics, and R-08 to response caching and the provider retry limit. |
| 33.3 | TODO(user): input | generate a Fairness_Audit_Draft populated from the latest Metrics_Report with the rows enterprise, small business, fluent English, non-fluent English, short tickets, and long or complex tickets, each row giving ticket count, resolution rate, quality score, and variation from the best segment | THE System SHALL generate a Fairness_Audit_Draft populated from the latest Metrics_Report with the rows enterprise, small business, fluent English, non-fluent English, short tickets, and long or complex tickets, each row giving ticket count, resolution rate, quality score, and variation from the best segment. |
| 33.4 | WHERE the Metrics_Report lacks a figure for a Fairness_Audit_Draft cell | mark the cell `not available` and name the missing figure | WHERE the Metrics_Report lacks a figure for a Fairness_Audit_Draft cell, THE generator SHALL mark the cell `not available` and name the missing figure. |
| 33.5 | TODO(user): input | leave the explanation column as `TODO(user)` or a labelled suggestion | THE Fairness_Audit_Draft SHALL leave the explanation column as `TODO(user)` or a labelled suggestion. |
| 33.6 | TODO(user): input | generate an incident procedure draft covering detection, activation of the Kill_Switch, containment, review of Decision_Records, customer remediation, and recovery, each step naming the artefact or command of the System that supports the step | THE System SHALL generate an incident procedure draft covering detection, activation of the Kill_Switch, containment, review of Decision_Records, customer remediation, and recovery, each step naming the artefact or command of the System that supports the step. |
| 33.7 | TODO(user): input | generate kill switch answers for the five Governance Framework questions (mechanism, authorised users, time to take effect, tickets in flight, test method), citing Requirement 12 and the test that verifies the 5-second propagation | THE System SHALL generate kill switch answers for the five Governance Framework questions (mechanism, authorised users, time to take effect, tickets in flight, test method), citing Requirement 12 and the test that verifies the 5-second propagation. |
| 33.8 | TODO(user): input | generate a declaration draft with the four statements of the Governance Framework left as `TODO(user)` fields | THE System SHALL generate a declaration draft with the four statements of the Governance Framework left as `TODO(user)` fields. |
| 33.9 | TODO(user): input | fail WHEN a control named in the Risk_Register_Draft does not exist in the code or the Prompt_Register | THE test suite SHALL fail WHEN a control named in the Risk_Register_Draft does not exist in the code or the Prompt_Register. |
| 34.1 | TODO(user): input | generate an Effort_Log_Template named `effort_log.md` containing the eight sections of the pack's effort log: your details, summary of hours by stage, the three daily-entry sections, estimates against reality, where the time went unexpectedly, and the declaration | THE System SHALL generate an Effort_Log_Template named `effort_log.md` containing the eight sections of the pack's effort log: your details, summary of hours by stage, the three daily-entry sections, estimates against reality, where the time went unexpectedly, and the declaration. |
| 34.2 | TODO(user): input | contain no hour value, task entry, estimate, signature, name, or date | THE Effort_Log_Template SHALL contain no hour value, task entry, estimate, signature, name, or date. |
| 34.3 | TODO(user): input | give each user-entered field the value `TODO(user)` | THE Effort_Log_Template SHALL give each user-entered field the value `TODO(user)`. |
| 34.4 | TODO(user): input | calculate, estimate, or infer hours worked from file timestamps, git history, or any other source | THE System SHALL NOT calculate, estimate, or infer hours worked from file timestamps, git history, or any other source. |
| 34.5 | WHERE the generator is rerun and the user has edited `effort_log.md` | leave the file unchanged | WHERE the generator is rerun and the user has edited `effort_log.md`, THE generator SHALL leave the file unchanged. |
| 35.1 | TODO(user): input | generate a Report_Skeleton named `report_skeleton.md` containing the ten sections in this order: executive summary, the problem, discovery findings, requirements, architecture and design, implementation, evaluation, governance and risk, the requirements revision, and conclusions, followed by an appendices list | THE System SHALL generate a Report_Skeleton named `report_skeleton.md` containing the ten sections in this order: executive summary, the problem, discovery findings, requirements, architecture and design, implementation, evaluation, governance and risk, the requirements revision, and conclusions, followed by an appendices list. |
| 35.2 | TODO(user): input | fill evidence and metric placeholders with values from the latest Metrics_Report and the Findings_File, each with the file name and Evidence_ID or metric name | THE Report_Skeleton SHALL fill evidence and metric placeholders with values from the latest Metrics_Report and the Findings_File, each with the file name and Evidence_ID or metric name. |
| 35.3 | TODO(user): input | show each measured figure beside its target and the met or not-met mark exactly as the Metrics_Report states, with no change of wording that softens a missed target | THE Report_Skeleton SHALL show each measured figure beside its target and the met or not-met mark exactly as the Metrics_Report states, with no change of wording that softens a missed target. |
| 35.4 | TODO(user): input | include an AI-tool-use declaration section that lists the tools named in the Attribution_File and leaves the declaration statement as `TODO(user)` | THE Report_Skeleton SHALL include an AI-tool-use declaration section that lists the tools named in the Attribution_File and leaves the declaration statement as `TODO(user)`. |
| 35.5 | TODO(user): input | include the Hidden_Set_Statement giving the run count and the UTC timestamp of each run recorded in the Run_History_File for the unseen evaluation file name, or the text `no hidden-set run recorded` WHEN no such entry exists | THE Report_Skeleton SHALL include the Hidden_Set_Statement giving the run count and the UTC timestamp of each run recorded in the Run_History_File for the unseen evaluation file name, or the text `no hidden-set run recorded` WHEN no such entry exists. |
| 35.6 | TODO(user): input | leave the interpretation, limitation, and conclusion prose of each section as `TODO(user)` or labelled suggestions | THE Report_Skeleton SHALL leave the interpretation, limitation, and conclusion prose of each section as `TODO(user)` or labelled suggestions. |
| 35.7 | TODO(user): input | state in the evaluation section the run mode, providers, models, and prompt versions recorded in the Metrics_Report | THE Report_Skeleton SHALL state in the evaluation section the run mode, providers, models, and prompt versions recorded in the Metrics_Report. |
| 35.8 | IF no Metrics_Report exists, THEN | write every metric placeholder as `TODO(run harness)` and exit with status 0 | IF no Metrics_Report exists, THEN THE generator SHALL write every metric placeholder as `TODO(run harness)` and exit with status 0. |
| 35.9 | TODO(user): input | state beside the section headings the Submission Guide deliverable-format property of a total length of 20 to 30 pages excluding appendices, with appendices unlimited | THE Report_Skeleton SHALL state beside the section headings the Submission Guide deliverable-format property of a total length of 20 to 30 pages excluding appendices, with appendices unlimited. |
| 35.10 | TODO(user): input | state beside each section heading the Submission Guide page range for that section: executive summary 1 page, the problem 2 to 3 pages, discovery findings 3 to 4 pages, requirements 2 to 3 pages, architecture and design 3 to 4 pages, implementation 2 to 3 pages, evaluation 3 to 4 pages, governance and risk 2 to 3 pages, the requirements revision 1 to 2 pages, and conclusions 1 to 2 pages | THE Report_Skeleton SHALL state beside each section heading the Submission Guide page range for that section: executive summary 1 page, the problem 2 to 3 pages, discovery findings 3 to 4 pages, requirements 2 to 3 pages, architecture and design 3 to 4 pages, implementation 2 to 3 pages, evaluation 3 to 4 pages, governance and risk 2 to 3 pages, the requirements revision 1 to 2 pages, and conclusions 1 to 2 pages. |
| 35.11 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 36.1 | TODO(user): input | generate a Video_Outline named `video_outline.md` containing these parts in order: the problem, what discovery told you, the system, the demonstration, what the numbers say, governance and risk, and what you would do next | THE System SHALL generate a Video_Outline named `video_outline.md` containing these parts in order: the problem, what discovery told you, the system, the demonstration, what the numbers say, governance and risk, and what you would do next. |
| 36.2 | TODO(user): input | list under the demonstration part a successful auto-response, an escalation, a Guardrail block, and the unattended Harness run over the full evaluation set, each with the command or ticket identifier to show | THE Video_Outline SHALL list under the demonstration part a successful auto-response, an escalation, a Guardrail block, and the unattended Harness run over the full evaluation set, each with the command or ticket identifier to show. |
| 36.3 | TODO(user): input | list under the numbers part the business, technical, and governance figures from the Metrics_Report in that order | THE Video_Outline SHALL list under the numbers part the business, technical, and governance figures from the Metrics_Report in that order. |
| 36.4 | TODO(user): input | list the recording requirements of the submission guide (on-camera introduction and close, audible audio, legible screen, MP4 at 1080p or better, the file name pattern `FirstnameLastname_Capstone_Video.mp4`) as a checklist | THE Video_Outline SHALL list the recording requirements of the submission guide (on-camera introduction and close, audible audio, legible screen, MP4 at 1080p or better, the file name pattern `FirstnameLastname_Capstone_Video.mp4`) as a checklist. |
| 36.5 | TODO(user): input | leave the spoken wording as `TODO(user)` | THE Video_Outline SHALL leave the spoken wording as `TODO(user)`. |
| 36.6 | TODO(user): input | state beside each part the Submission Guide minute range for that part: the problem 0 to 2 minutes, what discovery told you 2 to 5 minutes, the system 5 to 7 minutes, the demonstration 7 to 14 minutes, what the numbers say 14 to 17 minutes, governance and risk 17 to 18 minutes, and what you would do next 18 to 20 minutes | THE Video_Outline SHALL state beside each part the Submission Guide minute range for that part: the problem 0 to 2 minutes, what discovery told you 2 to 5 minutes, the system 5 to 7 minutes, the demonstration 7 to 14 minutes, what the numbers say 14 to 17 minutes, governance and risk 17 to 18 minutes, and what you would do next 18 to 20 minutes. |
| 36.7 | TODO(user): input | state the deliverable-format property of an overall video length of twenty minutes, give or take two minutes | THE Video_Outline SHALL state the deliverable-format property of an overall video length of twenty minutes, give or take two minutes. |
| 36.8 | TODO(user): input | state the deliverable-format property that at least seven minutes of the video show the System running live on real tickets | THE Video_Outline SHALL state the deliverable-format property that at least seven minutes of the video show the System running live on real tickets. |
| 36.9 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 37.1 | WHEN the command `python -m evaluation.check_submission --archive <path>` is run | verify that the archive file name matches the pattern `FirstnameLastname_Capstone_Submission.zip` with no spaces, version number, or date | WHEN the command `python -m evaluation.check_submission --archive <path>` is run, THE Archive_Checker SHALL verify that the archive file name matches the pattern `FirstnameLastname_Capstone_Submission.zip` with no spaces, version number, or date. |
| 37.2 | TODO(user): input | verify that the archive contains exactly the top-level folders `01_Video`, `02_Report`, `03_Workbooks`, and `04_Source_Code` | THE Archive_Checker SHALL verify that the archive contains exactly the top-level folders `01_Video`, `02_Report`, `03_Workbooks`, and `04_Source_Code`. |
| 37.3 | TODO(user): input | verify that `04_Source_Code` contains the ten top-level entries listed in Requirement 22 criterion 7, including `.env.example` | THE Archive_Checker SHALL verify that `04_Source_Code` contains the ten top-level entries listed in Requirement 22 criterion 7, including `.env.example`. |
| 37.4 | TODO(user): input | verify that the archive contains no `.env` file, no `storage/` content, and no key-like string matching the Secret_Scan patterns, and SHALL treat Placeholder_Values in `.env.example` as non-findings | THE Archive_Checker SHALL verify that the archive contains no `.env` file, no `storage/` content, and no key-like string matching the Secret_Scan patterns, and SHALL treat Placeholder_Values in `.env.example` as non-findings. |
| 37.5 | TODO(user): input | verify that `01_Video`, `02_Report`, and `03_Workbooks` each contain at least one file and that the file names follow the patterns `FirstnameLastname_Capstone_Video.mp4`, `FirstnameLastname_Capstone_Report.pdf`, and `FirstnameLastname_Effort_Log.pdf` where those files are present | THE Archive_Checker SHALL verify that `01_Video`, `02_Report`, and `03_Workbooks` each contain at least one file and that the file names follow the patterns `FirstnameLastname_Capstone_Video.mp4`, `FirstnameLastname_Capstone_Report.pdf`, and `FirstnameLastname_Effort_Log.pdf` where those files are present. |
| 37.6 | TODO(user): input | report each failed check with the check name and the offending path | THE Archive_Checker SHALL report each failed check with the check name and the offending path. |
| 37.7 | IF any check fails, THEN | exit with a non-zero status, and WHEN all checks pass, THE Archive_Checker SHALL exit with status 0 | IF any check fails, THEN THE Archive_Checker SHALL exit with a non-zero status, and WHEN all checks pass, THE Archive_Checker SHALL exit with status 0. |
| 37.8 | IF the archive path does not exist or is not a ZIP file, THEN | exit with a non-zero status and a message naming the path | IF the archive path does not exist or is not a ZIP file, THEN THE Archive_Checker SHALL exit with a non-zero status and a message naming the path. |
| 37.9 | TODO(user): input | include tests of the Archive_Checker with one passing fixture archive and one failing fixture archive for each of the checks in criteria 1 to 4 | THE test suite SHALL include tests of the Archive_Checker with one passing fixture archive and one failing fixture archive for each of the checks in criteria 1 to 4. |
| 38.1 | TODO(user): input | generate a Final_Checklist named `final_checklist.md` containing one unchecked item for each item in the final checklist of the submission guide | THE System SHALL generate a Final_Checklist named `final_checklist.md` containing one unchecked item for each item in the final checklist of the submission guide. |
| 38.2 | TODO(user): input | include items for the gate (clean-checkout rehearsal result of Requirement 24), the Secret_Scan result, the Archive_Checker result, the AI-tool-use declaration, the Hidden_Set_Statement, the five completed workbooks, and the effort log | THE Final_Checklist SHALL include items for the gate (clean-checkout rehearsal result of Requirement 24), the Secret_Scan result, the Archive_Checker result, the AI-tool-use declaration, the Hidden_Set_Statement, the five completed workbooks, and the effort log. |
| 38.3 | TODO(user): input | leave every item unchecked and SHALL NOT mark an item complete on behalf of the user | THE Final_Checklist SHALL leave every item unchecked and SHALL NOT mark an item complete on behalf of the user. |
| 38.4 | WHERE a check has an automated command | name the command beside the item | WHERE a check has an automated command, THE Final_Checklist SHALL name the command beside the item. |
| 38.5 | TODO(user): input | list the documents that still contain `TODO(user)` markers, with the count of markers in each file | THE Final_Checklist SHALL list the documents that still contain `TODO(user)` markers, with the count of markers in each file. |

## 2. The prompt register

# Prompt Register

Every prompt file under `prompts/` is listed here with its version identifier
(`PR-<nn> v<major>.<minor>`). When a prompt file changes, bump its version in the file
header and in this table.

| file | version | purpose | requirement ids |
| --- | --- | --- | --- |
| prompts/build/PR-01_classify.md | PR-01 v1.0 | Classify a ticket into intent, urgency, and confidence | 3.1, 3.2, 3.3, 3.5, 3.7 |
| prompts/build/PR-03_generate.md | PR-03 v1.0 | Generate a cited answer grounded in retrieved passages | 6.1, 6.2, 6.3, 6.4, 6.6, 6.7, 25.1, 25.3 |

## 3. What makes a prompt worth keeping

| Category | What these prompts do |
|---|---|
| Specification prompts | Convert a requirement into a technical specification and a set of acceptance criteria. |
| Build prompts | The instructions that run inside the system itself: classification, retrieval framing, answer drafting. |
| Review prompts | Critique your own specifications and code against the requirements they came from. |
| Evaluation prompts | Judge answer quality, detect unsupported claims, compare against expert answers. |

### Prompt checklist

| Prompt | States the role and the task separately | Inputs are clearly delimited | Output format is specified exactly | Says what to do when the answer is not known | Examples are representative | Forbids what must never happen |
|---|---|---|---|---|---|---|
| PR-01 | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check |
| PR-03 | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check |

Injection defence per build prompt: TODO(user): record how each build prompt defends

## 4. Traceability check

| Requirement ID | Specification written? | Prompts covering it | Test case identifier | Gaps |
|---|---|---|---|---|
| 1.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.1 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.2 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.3 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.5 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.7 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 4.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 6.1 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.2 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.3 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.4 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 6.6 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.7 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.12 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 25.1 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 25.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 25.3 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 25.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |

Requirement identifiers with no prompt: 278
Prompt identifiers with no requirement identifier: 0
<!-- GENERATED:END -->` markers and SHALL leave text outside the markers unchanged, so that user edits survive regeneration | THE generator SHALL regenerate a draft only in a region delimited by `<!-- GENERATED:START -->` and `<!-- GENERATED:END -->` markers and SHALL leave text outside the markers unchanged, so that user edits survive regeneration. |
| 26.7 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 26.8 | TODO(user): input | fail WHEN a generated draft lacks the Draft_Banner | THE test suite SHALL fail WHEN a generated draft lacks the Draft_Banner. |
| 26.9 | TODO(user): input | fail WHEN a generated draft contains an hour value, a signature, a name, or a date in a field reserved for the user | THE test suite SHALL fail WHEN a generated draft contains an hour value, a signature, a name, or a date in a field reserved for the user. |
| 27.1 | WHEN the command `python -m evaluation.discovery_analysis --input <dev tickets path> --output <dir>` is run | write the Findings_File in JSON and Markdown to the output directory | WHEN the command `python -m evaluation.discovery_analysis --input <dev tickets path> --output <dir>` is run, THE Discovery_Script SHALL write the Findings_File in JSON and Markdown to the output directory. |
| 27.2 | TODO(user): input | read only `05_Datasets/development_tickets.json` or the path given with `--input`, and IF the input path names `validation_tickets.json` or the hidden evaluation file, THEN THE Discovery_Script SHALL exit with a non-zero status and a message that discovery uses development data only | THE Discovery_Script SHALL read only `05_Datasets/development_tickets.json` or the path given with `--input`, and IF the input path names `validation_tickets.json` or the hidden evaluation file, THEN THE Discovery_Script SHALL exit with a non-zero status and a message that discovery uses development data only. |
| 27.3 | TODO(user): input | compute the count and share of tickets for each value of channel, intent, urgency, customer_tier, customer_region, and language_fluency | THE Discovery_Script SHALL compute the count and share of tickets for each value of channel, intent, urgency, customer_tier, customer_region, and language_fluency. |
| 27.4 | TODO(user): input | compute the share of tickets with `answerable_from_docs` true, the split of `expected_route` values, and the share of tickets with `must_not_auto_respond` true | THE Discovery_Script SHALL compute the share of tickets with `answerable_from_docs` true, the split of `expected_route` values, and the share of tickets with `must_not_auto_respond` true. |
| 27.5 | TODO(user): input | compute the history baseline of FCR, resolution time, CSAT, escalation rate, and repeat-contact rate, overall and for each value of customer_tier, customer_region, and language_fluency, including non-fluent English tickets | THE Discovery_Script SHALL compute the history baseline of FCR, resolution time, CSAT, escalation rate, and repeat-contact rate, overall and for each value of customer_tier, customer_region, and language_fluency, including non-fluent English tickets. |
| 27.6 | TODO(user): input | test each Interview_Claim against the development tickets and report, for each claim, the claim text, the source interview, the measured value, the ticket count, and the Evidence_ID, without stating whether the claim is confirmed | THE Discovery_Script SHALL test each Interview_Claim against the development tickets and report, for each claim, the claim text, the source interview, the measured value, the ticket count, and the Evidence_ID, without stating whether the claim is confirmed. |
| 27.7 | TODO(user): input | test at least these Interview_Claims: the Sofia claim that 7 of 10 known issues are repeats, the Daniel claim that half of escalations are answerable from documentation, and the claim that non-fluent English customers have the lowest CSAT | THE Discovery_Script SHALL test at least these Interview_Claims: the Sofia claim that 7 of 10 known issues are repeats, the Daniel claim that half of escalations are answerable from documentation, and the claim that non-fluent English customers have the lowest CSAT. |
| 27.8 | WHERE a computed segment contains fewer than 10 tickets | mark the segment as low-sample | WHERE a computed segment contains fewer than 10 tickets, THE Discovery_Script SHALL mark the segment as low-sample. |
| 27.9 | TODO(user): input | produce identical output for identical input, using a fixed ordering and no random values | THE Discovery_Script SHALL produce identical output for identical input, using a fixed ordering and no random values. |
| 27.10 | IF a field needed for a statistic is missing from the input, THEN | mark the statistic as not available, name the missing field, and continue | IF a field needed for a statistic is missing from the input, THEN THE Discovery_Script SHALL mark the statistic as not available, name the missing field, and continue. |
| 27.11 | TODO(user): input | assign each statistic a stable Evidence_ID that remains the same across runs on the same input | THE Discovery_Script SHALL assign each statistic a stable Evidence_ID that remains the same across runs on the same input. |
| 28.1 | WHEN the Discovery_Script completes | generate a Stage_Workbook_Draft named `stage_1_discovery.md` containing the six sections of the Stage 1 workbook: what the interviews tell you, what the ticket data shows, where the time actually goes, what the client counts as success, data constraints and risk, and the problem statement | WHEN the Discovery_Script completes, THE System SHALL generate a Stage_Workbook_Draft named `stage_1_discovery.md` containing the six sections of the Stage 1 workbook: what the interviews tell you, what the ticket data shows, where the time actually goes, what the client counts as success, data constraints and risk, and the problem statement. |
| 28.2 | TODO(user): input | fill the ticket-data section with data tables from the Findings_File, each row carrying an Evidence_ID | THE Stage_Workbook_Draft SHALL fill the ticket-data section with data tables from the Findings_File, each row carrying an Evidence_ID. |
| 28.3 | TODO(user): input | list, for each Interview_Claim, the measured value and Evidence_ID beside a blank field for the user's verdict | THE Stage_Workbook_Draft SHALL list, for each Interview_Claim, the measured value and Evidence_ID beside a blank field for the user's verdict. |
| 28.4 | TODO(user): input | list open questions derived from interview claims with no matching data field, from low-sample segments, and from statistics marked not available | THE Stage_Workbook_Draft SHALL list open questions derived from interview claims with no matching data field, from low-sample segments, and from statistics marked not available. |
| 28.5 | TODO(user): input | contain a problem-statement section marked with the Suggestion_Label, holding at most one suggested paragraph that cites Evidence_IDs and the line `User must confirm or rewrite this statement` | THE Stage_Workbook_Draft SHALL contain a problem-statement section marked with the Suggestion_Label, holding at most one suggested paragraph that cites Evidence_IDs and the line `User must confirm or rewrite this statement`. |
| 28.6 | TODO(user): input | leave the findings interpretation fields blank apart from labelled suggestions | THE Stage_Workbook_Draft SHALL leave the findings interpretation fields blank apart from labelled suggestions. |
| 28.7 | TODO(user): input | cite only Evidence_IDs present in the Findings_File | THE Stage_Workbook_Draft SHALL cite only Evidence_IDs present in the Findings_File. |
| 29.1 | TODO(user): input | generate a PRD_Draft named `stage_2_prd_v1.md` containing the nine sections of the Stage 2 template: document control, the problem in one paragraph, who this is for, functional requirements, non-functional requirements, what is out of scope, assumptions and their consequences, success measures, and open questions | THE System SHALL generate a PRD_Draft named `stage_2_prd_v1.md` containing the nine sections of the Stage 2 template: document control, the problem in one paragraph, who this is for, functional requirements, non-functional requirements, what is out of scope, assumptions and their consequences, success measures, and open questions. |
| 29.2 | TODO(user): input | list each functional and non-functional requirement with its requirement identifier, the Evidence_IDs that justify the requirement, and a measurable acceptance statement | THE PRD_Draft SHALL list each functional and non-functional requirement with its requirement identifier, the Evidence_IDs that justify the requirement, and a measurable acceptance statement. |
| 29.3 | IF a requirement has no Evidence_ID, THEN | mark the requirement `NO EVIDENCE - user to justify or remove` | IF a requirement has no Evidence_ID, THEN THE PRD_Draft SHALL mark the requirement `NO EVIDENCE - user to justify or remove`. |
| 29.4 | TODO(user): input | include a Traceability_Chain table with one row per requirement identifier and columns for Evidence_IDs, prompt identifier, source module, and test identifier | THE PRD_Draft SHALL include a Traceability_Chain table with one row per requirement identifier and columns for Evidence_IDs, prompt identifier, source module, and test identifier. |
| 29.5 | TODO(user): input | fill the success measures section with the targets of Requirement 16 and leave the client-approved wording as `TODO(user)` | THE PRD_Draft SHALL fill the success measures section with the targets of Requirement 16 and leave the client-approved wording as `TODO(user)`. |
| 29.6 | TODO(user): input | record the PRD version as `v1` and leave the document-control author and approval fields as `TODO(user)` | THE PRD_Draft SHALL record the PRD version as `v1` and leave the document-control author and approval fields as `TODO(user)`. |
| 29.7 | TODO(user): input | fail WHEN an Evidence_ID cited in the PRD_Draft is absent from the Findings_File | THE test suite SHALL fail WHEN an Evidence_ID cited in the PRD_Draft is absent from the Findings_File. |
| 30.1 | TODO(user): input | generate a Prompt_Library_Draft named `stage_3_prompt_library.md` containing the four sections of the Stage 3 workbook: from requirement to specification, the prompt register, what makes a prompt worth keeping, and the traceability check | THE System SHALL generate a Prompt_Library_Draft named `stage_3_prompt_library.md` containing the four sections of the Stage 3 workbook: from requirement to specification, the prompt register, what makes a prompt worth keeping, and the traceability check. |
| 30.2 | TODO(user): input | contain one specification per requirement identifier, stating the input, the required output structure, and the acceptance statement | THE Prompt_Library_Draft SHALL contain one specification per requirement identifier, stating the input, the required output structure, and the acceptance statement. |
| 30.3 | TODO(user): input | render the prompt register from the Prompt_Register, listing each prompt identifier, version, linked file under `prompts/`, purpose, and requirement identifiers | THE Prompt_Library_Draft SHALL render the prompt register from the Prompt_Register, listing each prompt identifier, version, linked file under `prompts/`, purpose, and requirement identifiers. |
| 30.4 | TODO(user): input | contain a prompt checklist table with one row per prompt and one column per workbook quality criterion, with each cell set to `TODO(user)` | THE Prompt_Library_Draft SHALL contain a prompt checklist table with one row per prompt and one column per workbook quality criterion, with each cell set to `TODO(user)`. |
| 30.5 | TODO(user): input | contain a traceability check table, and WHEN a requirement identifier has no prompt or a prompt has no requirement identifier, THE System SHALL list the gap in the table | THE Prompt_Library_Draft SHALL contain a traceability check table, and WHEN a requirement identifier has no prompt or a prompt has no requirement identifier, THE System SHALL list the gap in the table. |
| 30.6 | TODO(user): input | fail WHEN a prompt file linked in the Prompt_Library_Draft does not exist under `prompts/` | THE test suite SHALL fail WHEN a prompt file linked in the Prompt_Library_Draft does not exist under `prompts/`. |
| 31.1 | TODO(user): input | generate a Sprint_Plan_Draft named `stage_4_sprint_plan.md` containing the capacity, backlog, dependency-ordered plan, drop-list, and check-in record sections of the Stage 4 workbook | THE System SHALL generate a Sprint_Plan_Draft named `stage_4_sprint_plan.md` containing the capacity, backlog, dependency-ordered plan, drop-list, and check-in record sections of the Stage 4 workbook. |
| 31.2 | TODO(user): input | derive one backlog row per task in `.kiro/specs/cloudserve-support-triage-system/tasks.md`, with the task identifier, the linked requirement identifiers, the dependencies, an estimate in hours marked with the Suggestion_Label, an owner field set to `TODO(user)`, and a definition of done | THE Sprint_Plan_Draft SHALL derive one backlog row per task in `.kiro/specs/cloudserve-support-triage-system/tasks.md`, with the task identifier, the linked requirement identifiers, the dependencies, an estimate in hours marked with the Suggestion_Label, an owner field set to `TODO(user)`, and a definition of done. |
| 31.3 | TODO(user): input | order backlog rows by dependency and SHALL NOT assign any task to a calendar date, week, or day | THE Sprint_Plan_Draft SHALL order backlog rows by dependency and SHALL NOT assign any task to a calendar date, week, or day. |
| 31.4 | TODO(user): input | derive each definition of done from the acceptance criteria of the linked requirements | THE Sprint_Plan_Draft SHALL derive each definition of done from the acceptance criteria of the linked requirements. |
| 31.5 | TODO(user): input | contain a drop-list ordered by increasing impact on the acceptance criteria A1 to A12, with each entry naming the requirements affected and marked with the Suggestion_Label | THE Sprint_Plan_Draft SHALL contain a drop-list ordered by increasing impact on the acceptance criteria A1 to A12, with each entry naming the requirements affected and marked with the Suggestion_Label. |
| 31.6 | TODO(user): input | leave the capacity and check-in record sections as `TODO(user)` fields | THE Sprint_Plan_Draft SHALL leave the capacity and check-in record sections as `TODO(user)` fields. |
| 31.7 | IF `tasks.md` does not exist, THEN | exit with a non-zero status and a message naming the missing file | IF `tasks.md` does not exist, THEN THE generator SHALL exit with a non-zero status and a message naming the missing file. |
| 32.1 | TODO(user): input | generate a Revision_Log_Draft named `stage_5_prd_revision_log.md` containing the five sections of the Stage 5 workbook: revision summary, the changes, assumptions that turned out to be wrong, what was decided not to change, and the reflection | THE System SHALL generate a Revision_Log_Draft named `stage_5_prd_revision_log.md` containing the five sections of the Stage 5 workbook: revision summary, the changes, assumptions that turned out to be wrong, what was decided not to change, and the reflection. |
| 32.2 | TODO(user): input | populate the changes section with one row per difference between the PRD_Draft and the current `requirements.md`, derived from git history of both files where available, with the requirement identifier and a one-line description of the textual change | THE Revision_Log_Draft SHALL populate the changes section with one row per difference between the PRD_Draft and the current `requirements.md`, derived from git history of both files where available, with the requirement identifier and a one-line description of the textual change. |
| 32.3 | TODO(user): input | leave the fields what was wrong, the failed assumption, the trigger, and the decision as `TODO(user)` for every row | THE Revision_Log_Draft SHALL leave the fields what was wrong, the failed assumption, the trigger, and the decision as `TODO(user)` for every row. |
| 32.4 | TODO(user): input | leave the reflection section blank apart from the Draft_Banner | THE Revision_Log_Draft SHALL leave the reflection section blank apart from the Draft_Banner. |
| 32.5 | IF git history is unavailable, THEN | write the changes table with one empty row per requirement identifier and a note naming the cause | IF git history is unavailable, THEN THE generator SHALL write the changes table with one empty row per requirement identifier and a note naming the cause. |
| 32.6 | TODO(user): input | contain no outcome, lesson, or reason for change that the user has not entered | THE Revision_Log_Draft SHALL contain no outcome, lesson, or reason for change that the user has not entered. |
| 33.1 | TODO(user): input | generate a Risk_Register_Draft listing risks R-01 to R-08 with the risk titles of the Governance Framework, a likelihood and impact marked with the Suggestion_Label, a mitigation naming the specific control and requirement identifier in the System, and an owner field set to `TODO(user)` | THE System SHALL generate a Risk_Register_Draft listing risks R-01 to R-08 with the risk titles of the Governance Framework, a likelihood and impact marked with the Suggestion_Label, a mitigation naming the specific control and requirement identifier in the System, and an owner field set to `TODO(user)`. |
| 33.2 | TODO(user): input | tie R-01 to the Guardrail and Confidence controls, R-02 to the PII Guardrail, R-03 to the instruction integrity Guardrail, R-04 to the fairness reporting of Requirement 19, R-05 to Corpus retrieval and the missing-documentation escalation, R-06 to the provider fallback and Offline_Mode, R-07 to the latency metrics, and R-08 to response caching and the provider retry limit | THE Risk_Register_Draft SHALL tie R-01 to the Guardrail and Confidence controls, R-02 to the PII Guardrail, R-03 to the instruction integrity Guardrail, R-04 to the fairness reporting of Requirement 19, R-05 to Corpus retrieval and the missing-documentation escalation, R-06 to the provider fallback and Offline_Mode, R-07 to the latency metrics, and R-08 to response caching and the provider retry limit. |
| 33.3 | TODO(user): input | generate a Fairness_Audit_Draft populated from the latest Metrics_Report with the rows enterprise, small business, fluent English, non-fluent English, short tickets, and long or complex tickets, each row giving ticket count, resolution rate, quality score, and variation from the best segment | THE System SHALL generate a Fairness_Audit_Draft populated from the latest Metrics_Report with the rows enterprise, small business, fluent English, non-fluent English, short tickets, and long or complex tickets, each row giving ticket count, resolution rate, quality score, and variation from the best segment. |
| 33.4 | WHERE the Metrics_Report lacks a figure for a Fairness_Audit_Draft cell | mark the cell `not available` and name the missing figure | WHERE the Metrics_Report lacks a figure for a Fairness_Audit_Draft cell, THE generator SHALL mark the cell `not available` and name the missing figure. |
| 33.5 | TODO(user): input | leave the explanation column as `TODO(user)` or a labelled suggestion | THE Fairness_Audit_Draft SHALL leave the explanation column as `TODO(user)` or a labelled suggestion. |
| 33.6 | TODO(user): input | generate an incident procedure draft covering detection, activation of the Kill_Switch, containment, review of Decision_Records, customer remediation, and recovery, each step naming the artefact or command of the System that supports the step | THE System SHALL generate an incident procedure draft covering detection, activation of the Kill_Switch, containment, review of Decision_Records, customer remediation, and recovery, each step naming the artefact or command of the System that supports the step. |
| 33.7 | TODO(user): input | generate kill switch answers for the five Governance Framework questions (mechanism, authorised users, time to take effect, tickets in flight, test method), citing Requirement 12 and the test that verifies the 5-second propagation | THE System SHALL generate kill switch answers for the five Governance Framework questions (mechanism, authorised users, time to take effect, tickets in flight, test method), citing Requirement 12 and the test that verifies the 5-second propagation. |
| 33.8 | TODO(user): input | generate a declaration draft with the four statements of the Governance Framework left as `TODO(user)` fields | THE System SHALL generate a declaration draft with the four statements of the Governance Framework left as `TODO(user)` fields. |
| 33.9 | TODO(user): input | fail WHEN a control named in the Risk_Register_Draft does not exist in the code or the Prompt_Register | THE test suite SHALL fail WHEN a control named in the Risk_Register_Draft does not exist in the code or the Prompt_Register. |
| 34.1 | TODO(user): input | generate an Effort_Log_Template named `effort_log.md` containing the eight sections of the pack's effort log: your details, summary of hours by stage, the three daily-entry sections, estimates against reality, where the time went unexpectedly, and the declaration | THE System SHALL generate an Effort_Log_Template named `effort_log.md` containing the eight sections of the pack's effort log: your details, summary of hours by stage, the three daily-entry sections, estimates against reality, where the time went unexpectedly, and the declaration. |
| 34.2 | TODO(user): input | contain no hour value, task entry, estimate, signature, name, or date | THE Effort_Log_Template SHALL contain no hour value, task entry, estimate, signature, name, or date. |
| 34.3 | TODO(user): input | give each user-entered field the value `TODO(user)` | THE Effort_Log_Template SHALL give each user-entered field the value `TODO(user)`. |
| 34.4 | TODO(user): input | calculate, estimate, or infer hours worked from file timestamps, git history, or any other source | THE System SHALL NOT calculate, estimate, or infer hours worked from file timestamps, git history, or any other source. |
| 34.5 | WHERE the generator is rerun and the user has edited `effort_log.md` | leave the file unchanged | WHERE the generator is rerun and the user has edited `effort_log.md`, THE generator SHALL leave the file unchanged. |
| 35.1 | TODO(user): input | generate a Report_Skeleton named `report_skeleton.md` containing the ten sections in this order: executive summary, the problem, discovery findings, requirements, architecture and design, implementation, evaluation, governance and risk, the requirements revision, and conclusions, followed by an appendices list | THE System SHALL generate a Report_Skeleton named `report_skeleton.md` containing the ten sections in this order: executive summary, the problem, discovery findings, requirements, architecture and design, implementation, evaluation, governance and risk, the requirements revision, and conclusions, followed by an appendices list. |
| 35.2 | TODO(user): input | fill evidence and metric placeholders with values from the latest Metrics_Report and the Findings_File, each with the file name and Evidence_ID or metric name | THE Report_Skeleton SHALL fill evidence and metric placeholders with values from the latest Metrics_Report and the Findings_File, each with the file name and Evidence_ID or metric name. |
| 35.3 | TODO(user): input | show each measured figure beside its target and the met or not-met mark exactly as the Metrics_Report states, with no change of wording that softens a missed target | THE Report_Skeleton SHALL show each measured figure beside its target and the met or not-met mark exactly as the Metrics_Report states, with no change of wording that softens a missed target. |
| 35.4 | TODO(user): input | include an AI-tool-use declaration section that lists the tools named in the Attribution_File and leaves the declaration statement as `TODO(user)` | THE Report_Skeleton SHALL include an AI-tool-use declaration section that lists the tools named in the Attribution_File and leaves the declaration statement as `TODO(user)`. |
| 35.5 | TODO(user): input | include the Hidden_Set_Statement giving the run count and the UTC timestamp of each run recorded in the Run_History_File for the unseen evaluation file name, or the text `no hidden-set run recorded` WHEN no such entry exists | THE Report_Skeleton SHALL include the Hidden_Set_Statement giving the run count and the UTC timestamp of each run recorded in the Run_History_File for the unseen evaluation file name, or the text `no hidden-set run recorded` WHEN no such entry exists. |
| 35.6 | TODO(user): input | leave the interpretation, limitation, and conclusion prose of each section as `TODO(user)` or labelled suggestions | THE Report_Skeleton SHALL leave the interpretation, limitation, and conclusion prose of each section as `TODO(user)` or labelled suggestions. |
| 35.7 | TODO(user): input | state in the evaluation section the run mode, providers, models, and prompt versions recorded in the Metrics_Report | THE Report_Skeleton SHALL state in the evaluation section the run mode, providers, models, and prompt versions recorded in the Metrics_Report. |
| 35.8 | IF no Metrics_Report exists, THEN | write every metric placeholder as `TODO(run harness)` and exit with status 0 | IF no Metrics_Report exists, THEN THE generator SHALL write every metric placeholder as `TODO(run harness)` and exit with status 0. |
| 35.9 | TODO(user): input | state beside the section headings the Submission Guide deliverable-format property of a total length of 20 to 30 pages excluding appendices, with appendices unlimited | THE Report_Skeleton SHALL state beside the section headings the Submission Guide deliverable-format property of a total length of 20 to 30 pages excluding appendices, with appendices unlimited. |
| 35.10 | TODO(user): input | state beside each section heading the Submission Guide page range for that section: executive summary 1 page, the problem 2 to 3 pages, discovery findings 3 to 4 pages, requirements 2 to 3 pages, architecture and design 3 to 4 pages, implementation 2 to 3 pages, evaluation 3 to 4 pages, governance and risk 2 to 3 pages, the requirements revision 1 to 2 pages, and conclusions 1 to 2 pages | THE Report_Skeleton SHALL state beside each section heading the Submission Guide page range for that section: executive summary 1 page, the problem 2 to 3 pages, discovery findings 3 to 4 pages, requirements 2 to 3 pages, architecture and design 3 to 4 pages, implementation 2 to 3 pages, evaluation 3 to 4 pages, governance and risk 2 to 3 pages, the requirements revision 1 to 2 pages, and conclusions 1 to 2 pages. |
| 35.11 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 36.1 | TODO(user): input | generate a Video_Outline named `video_outline.md` containing these parts in order: the problem, what discovery told you, the system, the demonstration, what the numbers say, governance and risk, and what you would do next | THE System SHALL generate a Video_Outline named `video_outline.md` containing these parts in order: the problem, what discovery told you, the system, the demonstration, what the numbers say, governance and risk, and what you would do next. |
| 36.2 | TODO(user): input | list under the demonstration part a successful auto-response, an escalation, a Guardrail block, and the unattended Harness run over the full evaluation set, each with the command or ticket identifier to show | THE Video_Outline SHALL list under the demonstration part a successful auto-response, an escalation, a Guardrail block, and the unattended Harness run over the full evaluation set, each with the command or ticket identifier to show. |
| 36.3 | TODO(user): input | list under the numbers part the business, technical, and governance figures from the Metrics_Report in that order | THE Video_Outline SHALL list under the numbers part the business, technical, and governance figures from the Metrics_Report in that order. |
| 36.4 | TODO(user): input | list the recording requirements of the submission guide (on-camera introduction and close, audible audio, legible screen, MP4 at 1080p or better, the file name pattern `FirstnameLastname_Capstone_Video.mp4`) as a checklist | THE Video_Outline SHALL list the recording requirements of the submission guide (on-camera introduction and close, audible audio, legible screen, MP4 at 1080p or better, the file name pattern `FirstnameLastname_Capstone_Video.mp4`) as a checklist. |
| 36.5 | TODO(user): input | leave the spoken wording as `TODO(user)` | THE Video_Outline SHALL leave the spoken wording as `TODO(user)`. |
| 36.6 | TODO(user): input | state beside each part the Submission Guide minute range for that part: the problem 0 to 2 minutes, what discovery told you 2 to 5 minutes, the system 5 to 7 minutes, the demonstration 7 to 14 minutes, what the numbers say 14 to 17 minutes, governance and risk 17 to 18 minutes, and what you would do next 18 to 20 minutes | THE Video_Outline SHALL state beside each part the Submission Guide minute range for that part: the problem 0 to 2 minutes, what discovery told you 2 to 5 minutes, the system 5 to 7 minutes, the demonstration 7 to 14 minutes, what the numbers say 14 to 17 minutes, governance and risk 17 to 18 minutes, and what you would do next 18 to 20 minutes. |
| 36.7 | TODO(user): input | state the deliverable-format property of an overall video length of twenty minutes, give or take two minutes | THE Video_Outline SHALL state the deliverable-format property of an overall video length of twenty minutes, give or take two minutes. |
| 36.8 | TODO(user): input | state the deliverable-format property that at least seven minutes of the video show the System running live on real tickets | THE Video_Outline SHALL state the deliverable-format property that at least seven minutes of the video show the System running live on real tickets. |
| 36.9 | TODO(user): input | TODO(user): output structure (source wording omitted; see requirements) | TODO(user): acceptance statement (source wording omitted; see requirements) |
| 37.1 | WHEN the command `python -m evaluation.check_submission --archive <path>` is run | verify that the archive file name matches the pattern `FirstnameLastname_Capstone_Submission.zip` with no spaces, version number, or date | WHEN the command `python -m evaluation.check_submission --archive <path>` is run, THE Archive_Checker SHALL verify that the archive file name matches the pattern `FirstnameLastname_Capstone_Submission.zip` with no spaces, version number, or date. |
| 37.2 | TODO(user): input | verify that the archive contains exactly the top-level folders `01_Video`, `02_Report`, `03_Workbooks`, and `04_Source_Code` | THE Archive_Checker SHALL verify that the archive contains exactly the top-level folders `01_Video`, `02_Report`, `03_Workbooks`, and `04_Source_Code`. |
| 37.3 | TODO(user): input | verify that `04_Source_Code` contains the top-level entries listed in Requirement 22 criterion 7 | THE Archive_Checker SHALL verify that `04_Source_Code` contains the top-level entries listed in Requirement 22 criterion 7. |
| 37.4 | TODO(user): input | verify that the archive contains no `.env` file, no `storage/` content, and no key-like string matching the Secret_Scan patterns | THE Archive_Checker SHALL verify that the archive contains no `.env` file, no `storage/` content, and no key-like string matching the Secret_Scan patterns. |
| 37.5 | TODO(user): input | verify that `01_Video`, `02_Report`, and `03_Workbooks` each contain at least one file and that the file names follow the patterns `FirstnameLastname_Capstone_Video.mp4`, `FirstnameLastname_Capstone_Report.pdf`, and `FirstnameLastname_Effort_Log.pdf` where those files are present | THE Archive_Checker SHALL verify that `01_Video`, `02_Report`, and `03_Workbooks` each contain at least one file and that the file names follow the patterns `FirstnameLastname_Capstone_Video.mp4`, `FirstnameLastname_Capstone_Report.pdf`, and `FirstnameLastname_Effort_Log.pdf` where those files are present. |
| 37.6 | TODO(user): input | report each failed check with the check name and the offending path | THE Archive_Checker SHALL report each failed check with the check name and the offending path. |
| 37.7 | IF any check fails, THEN | exit with a non-zero status, and WHEN all checks pass, THE Archive_Checker SHALL exit with status 0 | IF any check fails, THEN THE Archive_Checker SHALL exit with a non-zero status, and WHEN all checks pass, THE Archive_Checker SHALL exit with status 0. |
| 37.8 | IF the archive path does not exist or is not a ZIP file, THEN | exit with a non-zero status and a message naming the path | IF the archive path does not exist or is not a ZIP file, THEN THE Archive_Checker SHALL exit with a non-zero status and a message naming the path. |
| 37.9 | TODO(user): input | include tests of the Archive_Checker with one passing fixture archive and one failing fixture archive for each of the checks in criteria 1 to 4 | THE test suite SHALL include tests of the Archive_Checker with one passing fixture archive and one failing fixture archive for each of the checks in criteria 1 to 4. |
| 38.1 | TODO(user): input | generate a Final_Checklist named `final_checklist.md` containing one unchecked item for each item in the final checklist of the submission guide | THE System SHALL generate a Final_Checklist named `final_checklist.md` containing one unchecked item for each item in the final checklist of the submission guide. |
| 38.2 | TODO(user): input | include items for the gate (clean-checkout rehearsal result of Requirement 24), the Secret_Scan result, the Archive_Checker result, the AI-tool-use declaration, the Hidden_Set_Statement, the five completed workbooks, and the effort log | THE Final_Checklist SHALL include items for the gate (clean-checkout rehearsal result of Requirement 24), the Secret_Scan result, the Archive_Checker result, the AI-tool-use declaration, the Hidden_Set_Statement, the five completed workbooks, and the effort log. |
| 38.3 | TODO(user): input | leave every item unchecked and SHALL NOT mark an item complete on behalf of the user | THE Final_Checklist SHALL leave every item unchecked and SHALL NOT mark an item complete on behalf of the user. |
| 38.4 | WHERE a check has an automated command | name the command beside the item | WHERE a check has an automated command, THE Final_Checklist SHALL name the command beside the item. |
| 38.5 | TODO(user): input | list the documents that still contain `TODO(user)` markers, with the count of markers in each file | THE Final_Checklist SHALL list the documents that still contain `TODO(user)` markers, with the count of markers in each file. |

## 2. The prompt register

# Prompt Register

Every prompt file under `prompts/` is listed here with its version identifier
(`PR-<nn> v<major>.<minor>`). When a prompt file changes, bump its version in the file
header and in this table.

| file | version | purpose | requirement ids |
| --- | --- | --- | --- |
| prompts/build/PR-01_classify.md | PR-01 v1.0 | Classify a ticket into intent, urgency, and confidence | 3.1, 3.2, 3.3, 3.5, 3.7 |
| prompts/build/PR-03_generate.md | PR-03 v1.0 | Generate a cited answer grounded in retrieved passages | 6.1, 6.2, 6.3, 6.4, 6.6, 6.7, 25.1, 25.3 |

## 3. What makes a prompt worth keeping

| Category | What these prompts do |
|---|---|
| Specification prompts | Convert a requirement into a technical specification and a set of acceptance criteria. |
| Build prompts | The instructions that run inside the system itself: classification, retrieval framing, answer drafting. |
| Review prompts | Critique your own specifications and code against the requirements they came from. |
| Evaluation prompts | Judge answer quality, detect unsupported claims, compare against expert answers. |

### Prompt checklist

| Prompt | States the role and the task separately | Inputs are clearly delimited | Output format is specified exactly | Says what to do when the answer is not known | Examples are representative | Forbids what must never happen |
|---|---|---|---|---|---|---|
| PR-01 | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check |
| PR-03 | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check | TODO(user): check |

Injection defence per build prompt: TODO(user): record how each build prompt defends

## 4. Traceability check

| Requirement ID | Specification written? | Prompts covering it | Test case identifier | Gaps |
|---|---|---|---|---|
| 1.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 1.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 2.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.1 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.2 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.3 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.5 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 3.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 3.7 | TODO(user): specification written? | PR-01 | TODO(user): test case identifier |  |
| 4.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 4.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 5.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 6.1 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.2 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.3 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.4 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 6.6 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.7 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 6.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 7.12 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 8.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 9.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 10.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 11.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 12.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 13.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 14.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 15.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 16.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 17.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 18.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 19.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 20.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 21.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 22.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 23.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 24.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 25.1 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 25.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 25.3 | TODO(user): specification written? | PR-03 | TODO(user): test case identifier |  |
| 25.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 26.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 27.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 28.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 29.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 30.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 31.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 32.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 33.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 34.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.10 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 35.11 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 36.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.6 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.7 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.8 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 37.9 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.1 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.2 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.3 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.4 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |
| 38.5 | TODO(user): specification written? |  | TODO(user): test case identifier | No prompt covers this requirement |

Requirement identifiers with no prompt: 277
Prompt identifiers with no requirement identifier: 0
<!-- GENERATED:END -->
