"""Repository hygiene scanner (Requirement 22).

Shared by pytest (tests/test_repo_hygiene.py) and CI (`python scripts/repo_scan.py`).
Findings report file path, line number and pattern name, never the matched value.
"""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_DATA_FILE_BYTES = 1_048_576
MAX_SCAN_BYTES = 2 * 1024 * 1024
REQUIRED_TOP_LEVEL = [
    "README.md", "requirements.txt", "src", "prompts",
    "tests", "evaluation", "docs", "data", ".github/workflows", ".env.example",
]
ENV_EXAMPLE = ".env.example"

# Placeholder marker, excluded only when allow_placeholders=True.
PLACEHOLDER_RE = re.compile(r"your-[A-Za-z0-9_.-]*-here", re.IGNORECASE)

_VALUE = r"""["']?[A-Za-z0-9_\-./+=]{20,}"""
KEY_PATTERNS: dict[str, re.Pattern] = {
    "openrouter-key": re.compile(r"\bsk-or-[A-Za-z0-9_\-]{16,}"),
    "sk-key": re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"),
    "groq-key": re.compile(r"\bgsk_[A-Za-z0-9]{20,}"),
    "aws-access-key-id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "pem-private-key-header": re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----"),
    "credential-assignment": re.compile(
        r"""(?i)\b(?:api[_-]?key|token|password|passwd|secret)["']?\s*[:=]\s*""" + _VALUE
    ),
}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    pattern: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.pattern}"


def scan_content(text: str, allow_placeholders: bool = False, path: str = "") -> list[Finding]:
    """Return findings (line, pattern) for key-like strings in text. Pure."""
    findings: list[Finding] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for name, pat in KEY_PATTERNS.items():
            for m in pat.finditer(line):
                if allow_placeholders and PLACEHOLDER_RE.search(m.group(0)):
                    continue
                findings.append(Finding(path, lineno, name))
                break  # one finding per pattern per line
    return findings


def forbidden_tracked(paths: list[str]) -> list[str]:
    bad = []
    for p in paths:
        norm = p.replace("\\", "/")
        name = norm.rsplit("/", 1)[-1]
        is_env = name == ".env" or name.startswith(".env.")
        if (is_env and name != ENV_EXAMPLE) or norm.startswith("storage/"):
            bad.append(p)
    return bad


def parse_env_example(text: str) -> dict[str, str]:
    """Map variable name to value for the active ``NAME=value`` lines of an env template."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$", line)
        if m:
            values[m.group(1)] = m.group(2).strip().strip("\"'")
    return values


def _commented_names(text: str) -> set[str]:
    return set(re.findall(r"^\s*#\s*([A-Z][A-Z0-9_]*)\s*=", text, re.M))


def _is_placeholder_value(value: str) -> bool:
    return value == "" or re.fullmatch(PLACEHOLDER_RE.pattern, value, re.IGNORECASE) is not None


@dataclass(frozen=True)
class EnvIssue:
    kind: str  # "missing" or "non_placeholder_secret"
    variable: str

    def __str__(self) -> str:
        return f"{ENV_EXAMPLE}: {self.kind}: {self.variable}"


def env_example_issues(text: str, variables, secret_variables) -> list[EnvIssue]:
    """Variables absent from the template and secrets holding a non-placeholder value.

    ``variables`` is a name collection, or a mapping whose value ``None`` marks an optional
    variable that may stay commented out (``# NAME=``). Issues name the variable only and
    never contain its value.
    """
    parsed = parse_env_example(text)
    commented = _commented_names(text)
    issues: list[EnvIssue] = []
    for name in sorted(variables):
        optional = isinstance(variables, dict) and variables[name] is None
        if name not in parsed and not (optional and name in commented):
            issues.append(EnvIssue("missing", name))
    for name in sorted(secret_variables):
        if name in parsed and not _is_placeholder_value(parsed[name]):
            issues.append(EnvIssue("non_placeholder_secret", name))
    return issues


def oversize_data_files(paths_with_sizes: dict[str, int]) -> list[str]:
    return [
        p for p, size in paths_with_sizes.items()
        if p.replace("\\", "/").startswith("data/") and size > MAX_DATA_FILE_BYTES
    ]


def missing_top_level(present: set[str]) -> list[str]:
    have = {p.replace("\\", "/").strip("/") for p in present}
    return [r for r in REQUIRED_TOP_LEVEL if r not in have]


def _git(repo_root: Path, *args: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["git", *args], cwd=repo_root, capture_output=True, check=True
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"repository could not be read: git {' '.join(args)}") from exc


def tracked_files(repo_root: Path) -> list[Path]:
    out = _git(repo_root, "ls-files", "-z").stdout.decode("utf-8", "replace")
    return [Path(p) for p in out.split("\0") if p]


def _placeholders_allowed(rel: str) -> bool:
    rel = rel.replace("\\", "/")
    return rel in ("README.md", ENV_EXAMPLE) or rel.startswith("docs/")


def scan_tracked_files(repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for rel in tracked_files(repo_root):
        full = repo_root / rel
        try:
            if not full.is_file() or full.stat().st_size > MAX_SCAN_BYTES:
                continue
            raw = full.read_bytes()
        except OSError:
            continue
        if b"\0" in raw[:8192]:
            continue  # binary
        rel_s = rel.as_posix()
        findings.extend(
            scan_content(raw.decode("utf-8", "replace"), _placeholders_allowed(rel_s), rel_s)
        )
    return findings


def scan_history(repo_root: Path) -> list[Finding]:
    try:
        proc = subprocess.Popen(
            ["git", "log", "-p", "--all", "--no-color"],
            cwd=repo_root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
    except OSError as exc:
        raise RuntimeError("repository could not be read: git log") from exc
    findings: list[Finding] = []
    current = "(history)"
    seen: set[tuple[str, str]] = set()
    assert proc.stdout is not None
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace").rstrip("\n")
        if line.startswith("+++ "):
            current = line[4:].removeprefix("b/")
            continue
        if not line.startswith("+") or len(line) > 5000:
            continue
        for f in scan_content(line[1:], _placeholders_allowed(current), current):
            key = (f.path, f.pattern)
            if key not in seen:
                seen.add(key)
                findings.append(Finding(f.path, 0, f.pattern + " (history)"))
    if proc.wait() != 0:
        raise RuntimeError("repository could not be read: git log")
    return findings


def gitignore_missing(repo_root: Path) -> list[str]:
    gi = repo_root / ".gitignore"
    entries = set()
    if gi.is_file():
        entries = {l.strip().rstrip("/") for l in gi.read_text(encoding="utf-8").splitlines()}
    return [e for e in (".env", "storage") if e not in entries and "/" + e not in entries]


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    problems: list[str] = []
    try:
        files = tracked_files(repo_root)
        rels = [p.as_posix() for p in files]
        for p in forbidden_tracked(rels):
            problems.append(f"{p}: forbidden tracked file (.env variant or storage/)")
        sizes = {}
        for rel in rels:
            try:
                sizes[rel] = (repo_root / rel).stat().st_size
            except OSError:
                pass
        for p in oversize_data_files(sizes):
            problems.append(f"{p}: data file over {MAX_DATA_FILE_BYTES} bytes ({sizes[p]})")
        present = {r for r in REQUIRED_TOP_LEVEL if (repo_root / r).exists()}
        for m in missing_top_level(present):
            problems.append(f"{m}: required top-level entry missing")
        for e in gitignore_missing(repo_root):
            problems.append(f".gitignore: does not list {e}")
        example = repo_root / ENV_EXAMPLE
        if example.is_file():
            sys.path.insert(0, str(repo_root))
            from src.config import CONFIG_ENV_VARS, CONFIG_SECRET_VARS
            text = example.read_text(encoding="utf-8")
            problems.extend(
                str(i) for i in env_example_issues(text, CONFIG_ENV_VARS, CONFIG_SECRET_VARS)
            )
        problems.extend(str(f) for f in scan_tracked_files(repo_root))
        problems.extend(str(f) for f in scan_history(repo_root))
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for p in problems:
        print(p)
    if problems:
        print(f"{len(problems)} finding(s)", file=sys.stderr)
        return 1
    print("repo_scan: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
