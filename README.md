# CloudServe Support Triage System

## What this is

CloudServe is a cloud hosting company. Its support team receives tickets by email, chat, documentation comments and forum posts. This System reads each ticket and does one of two things:

- **Answers it automatically.** It finds the relevant passages in the CloudServe documentation, drafts a reply that cites them, and checks the reply before releasing it. Every automatic reply carries a label saying it was generated automatically and a way to reach a human agent.
- **Escalates it to a human.** When the System is not confident enough, when the ticket belongs to a class that must never be answered automatically, or when anything goes wrong, the ticket goes to a person.

Every decision is written to a local decision log (SQLite) with the reason for it. You can run the System three ways: as a web API (`python -m src.api`), as a batch evaluation over a ticket file (`python -m evaluation.harness`), or through the test suite. It works with no API key at all (see [Offline_Mode](#offline_mode)).

## Setup and run

Each step below has a command block and an "Expected result" line. The commands are POSIX-style (Linux, macOS, Git Bash, WSL). They are the same commands the CI clean-checkout rehearsal runs.

### Step 1. Clone and create the virtual environment

Replace `<repository-url>` with the URL of this repository.

```bash rehearse
git clone <repository-url> cloudserve-support-triage
cd cloudserve-support-triage
python -m venv .venv
. .venv/bin/activate
```

Expected result: a `cloudserve-support-triage` directory with a `.venv` directory inside it, and your shell prompt shows `(.venv)`.

Windows (PowerShell) alternative for activation: `.venv\Scripts\Activate.ps1`. In Windows `cmd`: `.venv\Scripts\activate.bat`. Use `py -m venv .venv` if `python` is not on your path.

### Step 2. Install the dependencies

```bash rehearse
pip install -r requirements.txt
```

Expected result: pip finishes with "Successfully installed ..." and no error.

### Step 3. Create the local `.env` file

The command below writes a `.env` file with the default value of every variable listed in [Configuration](#configuration), and a placeholder for each secret.

```bash rehearse
cat > .env <<'EOF'
LLM_PROVIDER=openrouter
LLM_FALLBACK_PROVIDER=groq
OPENROUTER_API_KEY=your-openrouter-key-here
GROQ_API_KEY=your-groq-key-here
MODEL_NAME=meta-llama/llama-3.1-8b-instruct
FALLBACK_MODEL_NAME=llama-3.1-8b-instant
LLM_TIMEOUT_SECONDS=20
LLM_MAX_RETRIES=3
ENABLE_RESPONSE_CACHE=true
EMBEDDING_MODEL=all-MiniLM-L6-v2
RETRIEVAL_TOP_K=5
ADMIN_TOKEN=your-token-here
API_HOST=127.0.0.1
API_PORT=8000
LOG_LEVEL=INFO
EOF
```

Expected result: a `.env` file exists in the repository root. Placeholder values count as "no key configured", so the System stays in Offline_Mode until you replace them with real keys.

Windows (PowerShell) alternative: create `.env` in a text editor and paste the lines above.

### Step 4. Start the API

```bash rehearse
python -m src.api
```

Expected result: the server logs "API ready" and listens on `http://127.0.0.1:8000`. `GET http://127.0.0.1:8000/health` returns JSON with `mode`, `kill_switch_active` and `corpus_doc_count`. Stop the server with Ctrl+C.

### Step 5. Run the evaluation harness

```bash rehearse
python -m evaluation.harness --input data/validation_tickets.json --output evaluation/results/sample_run
```

Expected result: the command exits with status 0 and writes the Metrics_Report and a decision log into `evaluation/results/sample_run`. It also appends one entry to `evaluation/results/run_history.jsonl`.

### Step 6. Run the tests

```bash rehearse
python -m pytest tests/ -v
```

Expected result: pytest reports all tests passed.

## Offline_Mode

Offline_Mode is on when neither the primary nor the fallback LLM provider has a usable API key. A key that is empty or a `your-...-here` placeholder is not usable. In Offline_Mode every step above (1 to 6) works with no API key and no network access to a model provider: the System retrieves passages from the local documentation and applies deterministic rules instead of calling a model. `GET /health` reports `"mode": "offline"`. The harness also runs with no `.env` file present, because every setting has a default.

## Configuration

All settings are environment variables read by `src/config.py` (and the provider keys by `src/llm_providers.py`). A `.env` file in the repository root is loaded when it exists; real environment variables take precedence. Relative paths resolve against the repository root.

`.env` is local, git-ignored and never committed. There is no `.env.example` in this repository: create `.env` from the list below (Step 3 writes it for you). Replace each `your-...-here` placeholder with your own value, and never put a real secret in the README, in `docs/`, or in a commit.

### Secrets

| Variable | Default | Placeholder form | Purpose |
| --- | --- | --- | --- |
| `OPENROUTER_API_KEY` | empty (none) | `your-openrouter-key-here` | API key for the OpenRouter provider |
| `GROQ_API_KEY` | empty (none) | `your-groq-key-here` | API key for the Groq provider |
| `ADMIN_TOKEN` | empty (none) | `your-token-here` | Token required in the `ADMIN_TOKEN` header of `/admin/kill-switch`. When unset or a placeholder, every admin request is rejected. |

### Other settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `openrouter` | Primary provider |
| `LLM_FALLBACK_PROVIDER` | `groq` | Fallback provider |
| `MODEL_NAME` | `meta-llama/llama-3.1-8b-instruct` | Model for the primary provider |
| `FALLBACK_MODEL_NAME` | `llama-3.1-8b-instant` | Model for the fallback provider |
| `LLM_TIMEOUT_SECONDS` | `20.0` | Per-call timeout |
| `LLM_MAX_RETRIES` | `3` | Retries per provider call |
| `ENABLE_RESPONSE_CACHE` | `true` | Cache model responses (`1`, `true`, `yes`, `on` enable) |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Embedding model for retrieval |
| `CONFIDENCE_THRESHOLD` | `0.80` (or the value in `config/routing_config.json`) | Minimum confidence to auto-respond |
| `RETRIEVAL_TOP_K` | `5` | Passages retrieved per ticket |
| `RETRIEVAL_MIN_SCORE` | unset (backend default: `0.40` embedding, `0.25` lexical) | Minimum passage score, 0 to 1 |
| `ROUTING_CONFIG_PATH` | `config/routing_config.json` | Routing configuration file |
| `DATA_DIR` | `data` | Data directory |
| `CORPUS_PATH` | `data/documentation.json` | Documentation corpus |
| `PROMPTS_DIR` | `prompts` | Prompt files |
| `STORAGE_DIR` | `storage` | Runtime state (git-ignored) |
| `DECISIONS_DB_PATH` | `storage/decisions.db` | Decision log (SQLite) |
| `CHROMA_PATH` | `storage/chroma` | Vector index |
| `KILL_SWITCH_PATH` | `storage/kill_switch.flag` | Kill switch flag file |
| `KILL_SWITCH_AUDIT_PATH` | `storage/kill_switch_audit.log` | Kill switch audit log |
| `RUN_HISTORY_PATH` | `evaluation/results/run_history.jsonl` | Append-only harness run history |
| `API_HOST` | `127.0.0.1` | API bind address |
| `API_PORT` | `8000` | API port |
| `LOG_LEVEL` | `INFO` | Log level |

## Evaluation harness options

```
python -m evaluation.harness --input <path> [--output <dir>] [--decision-log <path>] [--history <path>] [--run-count]
```

- `--input` (required): ticket file, JSON or JSON Lines.
- `--output`: output directory, created if missing.
- `--decision-log`: Decision_Log SQLite path. Default `<output>/decisions.db`, recreated each run.
- `--history`: run history file. Default `evaluation/results/run_history.jsonl`.
- `--run-count`: print how many history entries exist for the input file name, then exit without running anything. For example:

```bash
python -m evaluation.harness --input data/validation_tickets.json --run-count
```

## API endpoints

| Endpoint | Description |
| --- | --- |
| `POST /tickets` | Submit a ticket (`channel` and `body` required; `channel` is `email`, `chat`, `docs_comment` or `forum`). Returns the classification, confidence, action (`auto_respond` or `escalate`), answer, citations and reason. An invalid payload gets a 422 and is logged. |
| `GET /health` | Returns `mode` (`online` or `offline`), `kill_switch_active` and `corpus_doc_count`. |
| `GET /metrics` | Prometheus metrics. |
| `POST /admin/kill-switch` | Body `{"active": true}` or `{"active": false}`. Requires the `ADMIN_TOKEN` header to match the `ADMIN_TOKEN` setting, otherwise 401. An optional `X-Actor` header records who made the change. |

Example:

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{"channel": "chat", "body": "How do I reset my password?"}'

curl -X POST http://127.0.0.1:8000/admin/kill-switch \
  -H "ADMIN_TOKEN: <your admin token>" \
  -H "Content-Type: application/json" \
  -d '{"active": true}'
```

## Kill switch

The kill switch forces every ticket to a human. It is a flag file at `KILL_SWITCH_PATH` (default `storage/kill_switch.flag`). While the file exists, the switch is active and no ticket is answered automatically. The `/admin/kill-switch` endpoint creates or removes the file and appends an entry to `KILL_SWITCH_AUDIT_PATH`. You can also create the file by hand to stop automatic replies, and delete it to resume.

## Monitoring with Prometheus and Grafana

The API exposes Prometheus metrics at `/metrics`.

1. Start the API (Step 4).
2. Scrape it with Prometheus using the committed config: `prometheus --config.file=grafana/prometheus.yml`. It scrapes `localhost:8000/metrics` every 15 seconds. Change the target in `grafana/prometheus.yml` if you set a different `API_PORT`.
3. In Grafana, add the Prometheus server as a data source, then choose Dashboards, New, Import, and upload `grafana/dashboard.json`.

No `docker-compose` file is provided.

## Submission drafts

The generators below build the draft documents for the course submission from the real data in this repository. All output goes to `docs/submission/` (discovery findings go to `docs/evidence/`).

```
python -m evaluation.discovery_analysis
python -m evaluation.drafts.build_all --dev-tickets data/development_tickets.json --metrics <metrics.json> --history evaluation/results/run_history.jsonl --spec-dir <spec-dir> --tasks-file <tasks.md> --requirements-file <requirements.md>
python -m evaluation.check_submission --archive <zip>
```

- `build_all` runs discovery and every draft generator in order. `--metrics` and `--history` default to the newest `metrics.json` under `evaluation/results/` and to `run_history.jsonl`. `--output-dir` changes the output folder.
- The `.kiro` spec lives outside this repository, so the Stage 2, 4 and 5 generators take `--spec-dir`, `--tasks-file` and `--requirements-file` to find it.
- `check_submission` checks the layout of the archive you plan to submit.
- Every draft needs your review. Each one starts with a draft banner, and every field that needs your judgement (hours, names, dates, signatures, lessons, reasons) holds a `TODO(user)` marker. Fill these in yourself before you submit. Rerunning a generator replaces only the generated region of a file and keeps your edits. The effort log is written once and never overwritten.

## Maintaining ATTRIBUTION.md

`docs/ATTRIBUTION.md` lists every third-party library, snippet and dataset, and every piece of model-generated code in this repository. Each new third-party or model-generated contribution is added to `docs/ATTRIBUTION.md` in the same change that introduces it, not afterwards. A change that adds a dependency to `requirements.txt`, copies a snippet, or includes model-generated code is incomplete without its attribution entry.
