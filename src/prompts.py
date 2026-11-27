"""Prompt loader and startup validation (Requirement 17).

Each prompt file starts with a header line ``# PR-<nn> v<major>.<minor>``. The loader
fails with a ``PromptError`` naming the file when it is missing or has no valid header.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from src import config

VERSION_PATTERN = re.compile(r"PR-\d{2,} v\d+\.\d+")
_HEADER_RE = re.compile(r"^\s*#\s*(" + VERSION_PATTERN.pattern + r")\s*$")

# Prompt files the code references, keyed by prompt identifier (relative to PROMPTS_DIR).
PROMPT_FILES: dict[str, str] = {
    "PR-01": "build/PR-01_classify.md",
    "PR-03": "build/PR-03_generate.md",
}


class PromptError(RuntimeError):
    """Raised at startup when a referenced prompt file is missing or unversioned."""


@dataclass(frozen=True)
class Prompt:
    file: str
    prompt_version: str
    text: str


def load_prompt(relative_path: str, prompts_dir: Path | None = None) -> Prompt:
    """Load a prompt file and return its text and ``prompt_version`` string."""
    base = Path(prompts_dir) if prompts_dir is not None else config.PROMPTS_DIR
    path = base / relative_path
    label = f"prompts/{relative_path}"
    if not path.is_file():
        raise PromptError(f"prompt file missing: {label}")
    text = path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if line.strip():
            match = _HEADER_RE.match(line)
            if match:
                return Prompt(file=label, prompt_version=match.group(1), text=text)
            break
    raise PromptError(
        f"prompt file has no version header (expected '# PR-<nn> v<major>.<minor>' "
        f"on the first line): {label}"
    )


def load_prompt_by_id(prompt_id: str, prompts_dir: Path | None = None) -> Prompt:
    """Load a prompt by identifier such as ``PR-01``."""
    try:
        return load_prompt(PROMPT_FILES[prompt_id], prompts_dir)
    except KeyError:
        raise PromptError(f"unknown prompt identifier: {prompt_id}") from None


def validate_prompts(prompts_dir: Path | None = None) -> dict[str, str]:
    """Check every referenced prompt at startup. Return ``{prompt_id: prompt_version}``."""
    return {pid: load_prompt(rel, prompts_dir).prompt_version for pid, rel in PROMPT_FILES.items()}
