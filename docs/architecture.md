# Architecture

This document describes how the CloudServe Support Triage System is built and why the main parameters were chosen. Paths are relative to the repository root.

## 1. Pipeline

Each ticket passes through six stages. The pipeline is a LangGraph state machine in `src/pipeline.py`. Every stage that takes a decision writes a Decision_Record to the SQLite Decision_Log (`src/logging_store.py`).

```mermaid
flowchart LR
    T[Ticket<br/>email / chat / docs_comment / forum] --> I[Ingest<br/>src/ingest.py]
    I --> C[Classify<br/>src/classify.py]
    C --> R[Retrieve<br/>src/retrieve.py]
    R --> RT{Route<br/>src/route.py}
    RT -- escalate --> E[Escalation record<br/>draft + passages]
    RT -- auto_respond --> G[Generate<br/>src/generate.py]
    G --> V{Validate<br/>src/guardrails.py}
    V -- all 5 guardrails pass --> A[Answer released<br/>with Automated_Label]
    V -- any guardrail fails --> E
    I -. empty / malformed .-> RT
    K[(Kill switch<br/>src/kill_switch.py)] -.-> RT
    K -.-> V
    C -.-> L[(Decision_Log<br/>SQLite)]
    RT -.-> L
    G -.-> L
    V -.-> L
```

| Stage | Module | Decision_Record stage | What it does |
|---|---|---|---|
| Ingest | `src/ingest.py` | none (routing record covers failures) | Normalises the four channels into one Normalised_Ticket. Empty, malformed and unknown-channel tickets are flagged, not dropped. |
| Classify | `src/classify.py`, `src/calibration.py` | `classification` | LLM classification with the Offline_Classifier as fallback. Confidence is calibrated with the isotonic table in `config/routing_config.json`. |
| Retrieve | `src/retrieve.py` | folded into `routing` (`sources_used`) | Top-k passages from the Corpus, or an empty result below the minimum score. |
| Route | `src/route.py` | `routing` | Pure function, no LLM. Escalates on kill switch, empty ticket, must-not-auto-respond class, missing or low confidence, or no passages. |
| Generate | `src/generate.py` | `generation` | Cited JSON answer from the retrieved passages, or an extractive answer offline. |
| Validate | `src/guardrails.py` | `validation` | Runs all five guardrails plus the Automated_Label check. Any failure blocks and escalates. |

Supporting components: `src/llm_providers.py` (providers), `src/metrics.py` (Prometheus), `src/api.py` (FastAPI), `src/pii.py` (PII detection), `src/config.py` (settings), `evaluation/` (harness, calibration, reports, run history), `scripts/` (offline classifier tables, repository scan).

Document identity: documents are keyed by `doc_id` everywhere. The `id` field is never read.

## 2. Chunking and retrieval

- Splitter: `RecursiveCharacterTextSplitter` with `chunk_size=800` and `chunk_overlap=120` characters (`CHUNK_SIZE`, `CHUNK_OVERLAP` in `src/retrieve.py`).
- Each chunk is keyed `doc_id::index`. The document title is prepended to the indexed text but not to the returned passage text.
- Backends: a persistent Chroma collection (cosine similarity, `all-MiniLM-L6-v2`) and an in-process lexical backend (IDF-weighted term overlap blended with TF-IDF cosine). The lexical backend is used when the embedding model cannot be loaded or downloaded (Requirements 4.7, 10.8).
- `RETRIEVAL_TOP_K` defaults to 5. Results are in non-increasing score order, ties broken by `chunk_id`.
- Minimum score (`src/config.py`): 0.40 for the embedding backend and 0.25 for the lexical backend. `RETRIEVAL_MIN_SCORE` overrides both. Chroma cosine scores for loosely related documents sit at 0.31 to 0.36, which is why the embedding default is higher. On the development tickets, 0.40 keeps 328 of 357 expected-document hits and 0.25 keeps 345 (measurement recorded in the comment in `src/config.py`). Only development tickets were used to choose these values.
- Passages below the minimum are dropped. An empty result escalates the ticket with the reason that no relevant documentation was found (Requirement 4.5).

## 3. Provider policy

Implemented in `src/llm_providers.py`.

- Primary provider: `LLM_PROVIDER`, default `openrouter`. Fallback: `LLM_FALLBACK_PROVIDER`, default `groq`. Keys come only from `OPENROUTER_API_KEY` and `GROQ_API_KEY`. Template placeholders such as `your-key-here` count as unset.
- Default models: `MODEL_NAME=meta-llama/llama-3.1-8b-instruct` (primary), `FALLBACK_MODEL_NAME=llama-3.1-8b-instant` (fallback).
- Timeout: `LLM_TIMEOUT_SECONDS`, default 20 s, applied to every call.
- Retry: on HTTP 429, exponential backoff with jitter (base 1 s, cap 30 s), up to `LLM_MAX_RETRIES` (default 3). A `Retry-After` header is honoured, capped at 60 s. HTTP 401 and 403 are not retried.
- Fallback: when retries are exhausted, or the primary times out or returns a server error, the request goes to the fallback provider.
- Cache: `ENABLE_RESPONSE_CACHE` (default true). Responses are cached by provider, model, prompt version and input hash, so repeat runs reuse results.
- Offline_Mode: entered when no usable key exists for either provider, the network is unreachable, or both providers fail. Classification uses the deterministic Offline_Classifier (keyword matching plus embedding similarity, tables in `config/offline_classifier.json`). Generation is extractive or the ticket is escalated. The mode is logged as a warning and exposed on `/metrics` as `offline_mode_active`.
- Every provider failure increments `provider_failures_total` and is recorded in the Decision_Record reason.

## 4. Routing threshold derivation

The threshold and the must-not-auto-respond list are derived from the development tickets only. The validation set and any unseen file are never read by the derivation (Requirement 15.10).

- Script: `python -m evaluation.calibrate`. Input: `data/development_tickets.json`. Output: `config/routing_config.json`.
- Calibration: isotonic regression with Laplace smoothing, fitted with 5-fold grouped cross-validation. Steps pool at least 80 samples (`MIN_BLOCK`), the smallest block that kept every cross-validated bin within 5 percentage points of observed accuracy. Larger blocks (100 and 125) did not.
- Threshold scan: 0.50 to 0.99 on out-of-fold calibrated confidence. The cost is `5.0 * wrong_auto_answers + 1.0 * unnecessary_escalations`, because a wrong auto-answer reaches a customer while an unnecessary escalation costs one human review. Candidates below 0.80 are excluded (`THRESHOLD_FLOOR`) and ties resolve to the lowest threshold.
- Result: `confidence_threshold` 0.80. On the 500 development tickets this auto-responds 413 with 10 wrong auto-answers (auto precision 0.9758). Held-out intent accuracy is 0.974.
- Must-not-auto-respond classes: `compliance_request`, `feature_request`, `security_incident`, `unclear_request`. They cover all 87 flagged development tickets (26, 20, 26 and 15). No class has unflagged tickets.
- Threshold precedence at runtime: `CONFIDENCE_THRESHOLD` environment variable, then `routing_config.json`, then 0.80.
- The file stores the supporting counts, the candidate table around the chosen value and the calibration report, so the derivation can be audited.

## 5. Metrics and Prometheus

`src/api.py` serves `/metrics` in Prometheus text format. Series from `src/metrics.py`:

| Series | Type | Purpose |
|---|---|---|
| `tickets_processed_total` | counter | Tickets by final action (auto-responded, escalated, blocked) |
| `guardrail_blocks_total` | counter | Guardrail activations by type |
| `pii_detections_total` | counter | PII detections |
| `provider_failures_total` | counter | Provider failures |
| `decision_log_write_failures_total` | counter | Failed Decision_Log writes |
| `ticket_processing_seconds` | histogram | End-to-end latency, buckets 0.1 to 10 s |
| `classification_confidence` | histogram | Confidence distribution |
| `kill_switch_active` | gauge | Kill switch state |
| `offline_mode_active` | gauge | Offline_Mode state |

Scrape config (`grafana/prometheus.yml`), for a Prometheus started separately. There is no `docker-compose` file (Requirement 14.6):

```yaml
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: cloudserve-support-triage
    metrics_path: /metrics
    static_configs:
      - targets: ["localhost:8000"]   # API port (uvicorn default)
```

The dashboard is `grafana/dashboard.json`. Import it into Grafana and point it at the Prometheus data source. If `API_PORT` is changed, change the target as well.

## 6. Run history

`evaluation/run_history.py` appends one JSON object per Harness run to `evaluation/results/run_history.jsonl`. The file and its parent directory are created when absent, earlier entries are never overwritten, and each entry holds the UTC timestamp, system version (git commit hash, or `unknown`), ticket count, input file name, run mode and output directory. `python -m evaluation.harness --input <file> --run-count` prints the number of entries for that file. A write failure logs a warning, does not stop the run, and is recorded in the Metrics_Report. The path can be changed with `RUN_HISTORY_PATH`.

## 7. Repository scan

`scripts/repo_scan.py` is the Secret_Scan and layout check (Requirement 22). pytest (`tests/test_repo_hygiene.py`) and the CI workflow (`.github/workflows/`) both run it, so both apply the same rules. It fails when:

- a tracked file (or the git history) matches a key-like pattern (OpenRouter, `sk-`, Groq `gsk_`, AWS key IDs, PEM private key headers, or a credential assignment). Findings report the file, line and pattern name, never the matched value.
- `.env`, any `.env.*` variant other than `.env.example`, or any file under `storage/` is tracked.
- a tracked file under `data/` is larger than 1 MB.
- a required top-level entry is missing: `README.md`, `requirements.txt`, `src/`, `prompts/`, `tests/`, `evaluation/`, `docs/`, `data/`, `.github/workflows/`, `.env.example`.

`.env` and `storage/` are listed in `.gitignore`. `.env.example` is committed, scanned with placeholders allowed, and checked against `CONFIG_ENV_VARS` and `CONFIG_SECRET_VARS` in `src/config.py` by `env_example_issues()`, which names a missing variable or a non-placeholder secret and never prints a value.

## 8. Kill switch and storage

- `src/kill_switch.py` reads a flag file (`KILL_SWITCH_PATH`) and the admin endpoint `POST /admin/kill-switch` (requires the `ADMIN_TOKEN` header, otherwise HTTP 401). State changes apply to the next ticket within 5 seconds. The pipeline re-checks the switch before releasing an answer. Each change writes an audit entry (timestamp, actor) to `KILL_SWITCH_AUDIT_PATH`.
- Runtime state lives under `storage/` (`decisions.db`, `chroma/`, kill switch files). The directory is created on first use and is git-ignored.
