"""Central configuration for the CloudServe Support Triage System.

All settings come from environment variables with defaults, so a run works with no
``.env`` file present. A ``.env`` file in the repository root is loaded only when it
exists. Relative paths are resolved against the repository root, so the system works
from any clone directory.
"""

from __future__ import annotations

import math
import os
import re
from pathlib import Path

# --- Repository root and fixed locations ------------------------------------------------

REPO_ROOT: Path = Path(__file__).resolve().parent.parent


def _load_dotenv_if_present() -> None:
    """Load ``<repo>/.env`` into the environment only when the file exists."""
    env_file = REPO_ROOT / ".env"
    if not env_file.is_file():
        return
    try:
        from dotenv import load_dotenv
    except ImportError:  # python-dotenv is optional at runtime
        return
    load_dotenv(env_file, override=False)


_load_dotenv_if_present()


# --- Helpers ----------------------------------------------------------------------------


_PLACEHOLDER_KEY_RE = re.compile(r"^your[-_].*[-_]here$", re.IGNORECASE)


def is_placeholder_key(value: str | None) -> bool:
    """True for an empty value or a template placeholder such as ``your-key-here``."""
    stripped = (value or "").strip()
    return stripped == "" or bool(_PLACEHOLDER_KEY_RE.match(stripped))


def _env_str(name: str, default: str) -> str:
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def _env_float(name: str, default: float) -> float:
    try:
        value = float(os.environ.get(name, "").strip())
    except ValueError:
        return default
    return value if math.isfinite(value) else default


def _env_int(name: str, default: int, minimum: int = 0) -> int:
    try:
        value = int(os.environ.get(name, "").strip())
    except ValueError:
        return default
    return value if value >= minimum else default


def _env_bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def resolve_path(value: str | os.PathLike[str]) -> Path:
    """Resolve ``value`` against the repository root unless it is already absolute."""
    path = Path(value).expanduser()
    return path if path.is_absolute() else (REPO_ROOT / path).resolve()


def _env_path(name: str, default: Path | str) -> Path:
    return resolve_path(_env_str(name, str(default)))


# --- Disclosure constants (Requirement 25) -----------------------------------------------

AUTOMATED_LABEL: str = "This reply was generated automatically."
HUMAN_AGENT_ROUTE: str = (
    "To reach a human support agent, reply with the word \"human\" "
    "or contact CloudServe Support through your account's support portal."
)
AUTOMATED_DRAFT_BANNER: str = "AUTOMATED DRAFT - review before sending"

# --- Paths ------------------------------------------------------------------------------

DATA_DIR: Path = _env_path("DATA_DIR", "data")
CORPUS_PATH: Path = _env_path("CORPUS_PATH", DATA_DIR / "documentation.json")
PROMPTS_DIR: Path = _env_path("PROMPTS_DIR", "prompts")
STORAGE_DIR: Path = _env_path("STORAGE_DIR", "storage")
DECISIONS_DB_PATH: Path = _env_path("DECISIONS_DB_PATH", STORAGE_DIR / "decisions.db")
CHROMA_PATH: Path = _env_path("CHROMA_PATH", STORAGE_DIR / "chroma")
KILL_SWITCH_PATH: Path = _env_path("KILL_SWITCH_PATH", STORAGE_DIR / "kill_switch.flag")
KILL_SWITCH_AUDIT_PATH: Path = _env_path(
    "KILL_SWITCH_AUDIT_PATH", STORAGE_DIR / "kill_switch_audit.log"
)
RUN_HISTORY_PATH: Path = _env_path(
    "RUN_HISTORY_PATH", REPO_ROOT / "evaluation" / "results" / "run_history.jsonl"
)

# --- LLM providers ----------------------------------------------------------------------

LLM_PROVIDER: str = _env_str("LLM_PROVIDER", "openrouter").lower()
LLM_FALLBACK_PROVIDER: str = _env_str("LLM_FALLBACK_PROVIDER", "groq").lower()
OPENROUTER_API_KEY: str = _env_str("OPENROUTER_API_KEY", "")
GROQ_API_KEY: str = _env_str("GROQ_API_KEY", "")
MODEL_NAME: str = _env_str("MODEL_NAME", "meta-llama/llama-3.1-8b-instruct")
FALLBACK_MODEL_NAME: str = _env_str("FALLBACK_MODEL_NAME", "llama-3.1-8b-instant")
LLM_TIMEOUT_SECONDS: float = _env_float("LLM_TIMEOUT_SECONDS", 20.0)
LLM_MAX_RETRIES: int = _env_int("LLM_MAX_RETRIES", 3)
ENABLE_RESPONSE_CACHE: bool = _env_bool("ENABLE_RESPONSE_CACHE", True)

# --- Retrieval and routing --------------------------------------------------------------

EMBEDDING_MODEL: str = _env_str("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
ROUTING_CONFIG_PATH: Path = _env_path("ROUTING_CONFIG_PATH", REPO_ROOT / "config" / "routing_config.json")


def _load_routing_config() -> dict:
    """Load the derived routing config (Requirement 5.8); empty dict when missing or invalid."""
    import json

    try:
        with open(ROUTING_CONFIG_PATH, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


ROUTING_CONFIG: dict = _load_routing_config()


def _file_threshold(default: float) -> float:
    value = ROUTING_CONFIG.get("confidence_threshold")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return default
    return float(value) if 0.0 <= value <= 1.0 else default


# Precedence: CONFIDENCE_THRESHOLD env var, then routing_config.json, then 0.80.
CONFIDENCE_THRESHOLD: float = _env_float("CONFIDENCE_THRESHOLD", _file_threshold(0.80))
_raw_mnar = ROUTING_CONFIG.get("must_not_auto_respond_classes")
MUST_NOT_AUTO_RESPOND_CLASSES: tuple[str, ...] = (
    tuple(str(c) for c in _raw_mnar) if isinstance(_raw_mnar, list) else ()
)
RETRIEVAL_TOP_K: int = _env_int("RETRIEVAL_TOP_K", 5, minimum=1)
# Minimum passage score. Chroma cosine scores for loosely related documents sit at
# 0.31-0.36, so the embedding default is higher than the lexical one. On the development
# set, 0.4 keeps 328/357 expected-doc hits (0.25 keeps 345). RETRIEVAL_MIN_SCORE
# overrides both backend defaults.
RETRIEVAL_MIN_SCORE_EMBEDDING: float = 0.40
RETRIEVAL_MIN_SCORE_LEXICAL: float = 0.25
RETRIEVAL_MIN_SCORE: float | None = (
    _env_float("RETRIEVAL_MIN_SCORE", -1.0)
    if os.environ.get("RETRIEVAL_MIN_SCORE", "").strip()
    else None
)
if RETRIEVAL_MIN_SCORE is not None and not 0.0 <= RETRIEVAL_MIN_SCORE <= 1.0:
    RETRIEVAL_MIN_SCORE = None

# --- Admin and service ------------------------------------------------------------------

ADMIN_TOKEN: str = _env_str("ADMIN_TOKEN", "")
API_HOST: str = _env_str("API_HOST", "127.0.0.1")
API_PORT: int = _env_int("API_PORT", 8000, minimum=1)
LOG_LEVEL: str = _env_str("LOG_LEVEL", "INFO").upper()


# --- Registry of every environment variable this module reads ---------------------------
# Single source for `.env.example`, the README variable list and their completeness checks
# (Requirements 1.3, 22.9). Maps variable name to its default as written in `.env.example`;
# None means the variable is optional and stays commented out there. Keep it in step with
# the reads above.

CONFIG_ENV_VARS: dict[str, str | None] = {
    "LLM_PROVIDER": "openrouter",
    "LLM_FALLBACK_PROVIDER": "groq",
    "OPENROUTER_API_KEY": "your-openrouter-key-here",
    "GROQ_API_KEY": "your-groq-key-here",
    "MODEL_NAME": "meta-llama/llama-3.1-8b-instruct",
    "FALLBACK_MODEL_NAME": "llama-3.1-8b-instant",
    "LLM_TIMEOUT_SECONDS": "20",
    "LLM_MAX_RETRIES": "3",
    "ENABLE_RESPONSE_CACHE": "true",
    "EMBEDDING_MODEL": "all-MiniLM-L6-v2",
    "ROUTING_CONFIG_PATH": "config/routing_config.json",
    "CONFIDENCE_THRESHOLD": "0.80",
    "RETRIEVAL_TOP_K": "5",
    "RETRIEVAL_MIN_SCORE": None,
    "DATA_DIR": "data",
    "CORPUS_PATH": "data/documentation.json",
    "PROMPTS_DIR": "prompts",
    "STORAGE_DIR": "storage",
    "DECISIONS_DB_PATH": "storage/decisions.db",
    "CHROMA_PATH": "storage/chroma",
    "KILL_SWITCH_PATH": "storage/kill_switch.flag",
    "KILL_SWITCH_AUDIT_PATH": "storage/kill_switch_audit.log",
    "RUN_HISTORY_PATH": "evaluation/results/run_history.jsonl",
    "ADMIN_TOKEN": "your-token-here",
    "API_HOST": "127.0.0.1",
    "API_PORT": "8000",
    "LOG_LEVEL": "INFO",
}

# The subset of CONFIG_ENV_VARS that holds a secret; only a placeholder may be committed.
CONFIG_SECRET_VARS: tuple[str, ...] = ("OPENROUTER_API_KEY", "GROQ_API_KEY", "ADMIN_TOKEN")


def ensure_storage_dir() -> Path:
    """Create the storage directory on first use and return it."""
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    return STORAGE_DIR
