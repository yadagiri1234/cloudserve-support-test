# Attribution

This file lists third-party libraries, adapted snippets, datasets, models, and model-generated code used in this repository.

**Maintenance rule:** each new third-party or model-generated contribution is added to this file in the same change that introduces it.

## 1. Third-party libraries

Versions are the pins in `requirements.txt`. Licences were read from installed package metadata in `.venv` (`importlib.metadata`). Where a package is not installed in `.venv`, or the installed version differs from the pin, the entry says so. "verify" means the licence was not confirmed from local metadata and should be checked at the source URL.

| Library | Pinned version | Source | Licence |
|---|---|---|---|
| langgraph | 1.0.10 | https://pypi.org/project/langgraph/ | MIT |
| langchain-text-splitters | 1.0.0 | https://pypi.org/project/langchain-text-splitters/ | MIT |
| chromadb | 1.0.21 | https://pypi.org/project/chromadb/ | Apache-2.0 (classifier: Apache Software License) |
| sentence-transformers | 5.1.0 | https://pypi.org/project/sentence-transformers/ | Apache-2.0 |
| numpy | 2.2.6 | https://pypi.org/project/numpy/ | BSD (classifier: BSD License) |
| pandas | 2.3.2 | https://pypi.org/project/pandas/ | verify (not installed in `.venv`) |
| scikit-learn | 1.7.2 | https://pypi.org/project/scikit-learn/ | BSD-3-Clause (read from installed 1.9.1) |
| fastapi | 0.116.1 | https://pypi.org/project/fastapi/ | MIT |
| uvicorn | 0.35.0 | https://pypi.org/project/uvicorn/ | BSD-3-Clause |
| pydantic | 2.11.7 | https://pypi.org/project/pydantic/ | MIT (read from installed 2.14.4) |
| python-multipart | 0.0.20 | https://pypi.org/project/python-multipart/ | Apache-2.0 |
| prometheus-client | 0.22.1 | https://pypi.org/project/prometheus-client/ | Apache-2.0 AND BSD-2-Clause |
| httpx | 0.28.1 | https://pypi.org/project/httpx/ | BSD-3-Clause |
| requests | 2.32.5 | https://pypi.org/project/requests/ | Apache-2.0 |
| python-dotenv | 1.1.1 | https://pypi.org/project/python-dotenv/ | BSD-3-Clause (read from installed 1.2.4) |
| PyYAML | 6.0.2 | https://pypi.org/project/PyYAML/ | MIT (read from installed 6.0.4) |
| tqdm | 4.67.1 | https://pypi.org/project/tqdm/ | MPL-2.0 AND MIT (read from installed 4.70.1) |
| pytest | 8.4.2 | https://pypi.org/project/pytest/ | verify (not installed in `.venv`) |
| pytest-cov | 7.0.0 | https://pypi.org/project/pytest-cov/ | verify (not installed in `.venv`) |
| hypothesis | 6.138.14 | https://pypi.org/project/hypothesis/ | verify (not installed in `.venv`) |

Optional Grafana and Prometheus are used through the configuration files in `grafana/`; they are run as external tools and are not bundled.

## 2. Snippets, datasets, and models

| Item | Where used | Source | Licence / terms |
|---|---|---|---|
| Ticket and documentation datasets: `development_tickets.json`, `validation_tickets.json`, `documentation.json`, `ground_truth_responses.json` | `data/` | CloudServe capstone pack (`05_Datasets`) | Course-provided material; used for this course project under the course terms |
| Example snippets adapted from the pack's Setup Guide and Evaluation Framework (configuration, ingestion/retrieval and evaluation-metric examples) | `src/config.py`, `src/ingest.py`, `src/retrieve.py`, `evaluation/` | CloudServe capstone pack (`03_Reference/Setup_Guide.docx`, `03_Reference/Evaluation_Framework.docx`) | Course-provided material; adapted, not copied verbatim where the original pins conflicted (see `requirements.txt` header) |
| Environment variable template and original dependency list | `.env.example` layout, `requirements.txt` | CloudServe capstone pack (`06_Configuration`) | Course-provided material; adapted |
| Embedding model `all-MiniLM-L6-v2` | `src/ingest.py`, `src/retrieve.py` (via sentence-transformers) | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 | Apache-2.0 per the model card (verify at the source URL) |

## 3. Model-generated code

The code in this repository was produced with AI assistance. The tool was **Kiro**, an AI coding agent. The repository owner reviewed the generated code.

| File or module | Tool | Purpose |
|---|---|---|
| `src/api.py` | Kiro | FastAPI service endpoints |
| `src/calibration.py` | Kiro | Confidence calibration at runtime |
| `src/classify.py` | Kiro | Ticket classification |
| `src/config.py` | Kiro | Configuration loading |
| `src/generate.py` | Kiro | Draft response generation |
| `src/guardrails.py` | Kiro | Output guardrail checks |
| `src/ingest.py` | Kiro | Documentation ingestion into the vector store |
| `src/kill_switch.py` | Kiro | Kill switch for automated handling |
| `src/llm_providers.py` | Kiro | LLM provider clients (OpenRouter, Groq) |
| `src/logging_store.py` | Kiro | Persistent request and decision logging |
| `src/metrics.py` | Kiro | Prometheus metrics |
| `src/pii.py` | Kiro | PII detection and redaction |
| `src/pipeline.py` | Kiro | Pipeline orchestration (LangGraph) |
| `src/prompts.py` | Kiro | Prompt loading and rendering |
| `src/retrieve.py` | Kiro | Document retrieval |
| `src/route.py` | Kiro | Routing decisions |
| `src/__init__.py` | Kiro | Package marker |
| `evaluation/harness.py` | Kiro | Evaluation harness |
| `evaluation/calibrate.py` | Kiro | Calibration of thresholds from evaluation data |
| `evaluation/metrics_calc.py` | Kiro | Metric calculations |
| `evaluation/report.py` | Kiro | Evaluation report generation |
| `evaluation/run_history.py` | Kiro | Evaluation run history |
| `scripts/build_classifier_tables.py` | Kiro | Builds the offline classifier tables |
| `scripts/repo_scan.py` | Kiro | Repository scan script |
| `scripts/rehearse_clean_checkout.py` | Kiro | Clean-checkout rehearsal of the README steps |
| `evaluation/discovery_analysis.py` | Kiro | Discovery statistics with stable Evidence_IDs |
| `evaluation/check_submission.py` | Kiro | Submission archive checker |
| `evaluation/drafts/__init__.py`, `evaluation/drafts/common.py` | Kiro | Shared draft conventions: banner, markers, writer |
| `evaluation/drafts/build_all.py` | Kiro | Runs discovery and every draft generator |
| `evaluation/drafts/stage1.py`, `stage2_prd.py`, `stage3_prompts.py`, `stage4_sprint.py`, `stage5_revision_log.py` | Kiro | Stage 1 to 5 workbook drafts |
| `evaluation/drafts/governance.py` | Kiro | Governance drafts |
| `evaluation/drafts/effort_log.py`, `report_skeleton.py`, `video_outline.py`, `final_checklist.py` | Kiro | Effort log, report skeleton, video outline, final checklist |
| `evaluation/drafts/traceability_check.py` | Kiro | Requirements 1 to 38 traceability check |
| `config/offline_classifier.json`, `config/routing_config.json` | Kiro (generated or drafted) | Offline classifier and routing settings |
| `prompts/build/PR-01_classify.md`, `prompts/build/PR-03_generate.md`, `prompts/REGISTER.md` | Kiro | Prompt texts and prompt register |
| `grafana/dashboard.json`, `grafana/prometheus.yml` | Kiro | Monitoring dashboard and scrape configuration |
| `.github/workflows/ci.yml` | Kiro | Continuous integration workflow |
| `tests/` | Kiro | Unit and property-based tests |
| `README.md`, `docs/` | Kiro | Documentation |

## 4. Review and authorship

The repository owner reviewed the model-generated code listed above.

Author: TODO(user) — enter your name here and confirm the review.
