"""`.env.example` completeness tests (Requirements 22.9, 1.3).

Real-repo checks use src/config.py (ast scan) and the committed .env.example.
Failing cases use synthetic text. Key-shaped values are built at runtime from fragments
so this file stays clean under the repository scan.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import repo_scan as rs  # noqa: E402
from src import config  # noqa: E402

FAKE_KEY = "sk-or-" + "v1-" + "a1b2c3d4e5f6a7b8c9d0e1f2"
ENV_FUNCS = {"_env_str", "_env_float", "_env_int", "_env_bool", "_env_path"}


def _scan_config_reads() -> set[str]:
    """Variable names read by src/config.py: literal first args of _env_* and os.environ.get."""
    tree = ast.parse((ROOT / "src" / "config.py").read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and node.args):
            continue
        arg = node.args[0]
        if not (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
            continue
        func = node.func
        if isinstance(func, ast.Name) and func.id in ENV_FUNCS:
            names.add(arg.value)
        elif isinstance(func, ast.Attribute) and func.attr == "get" and ast.unparse(func.value) == "os.environ":
            names.add(arg.value)
    return names


def _synthetic(extra: dict[str, str], skip: set[str] = frozenset()) -> str:
    values = {n: (d if d is not None else "") for n, d in config.CONFIG_ENV_VARS.items()}
    values.update(extra)
    return "\n".join(f"{n}={v}" for n, v in values.items() if n not in skip)


def test_registry_matches_ast_scan_of_config():
    assert _scan_config_reads() == set(config.CONFIG_ENV_VARS)


def test_real_env_example_is_complete_and_secrets_are_placeholders():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    issues = rs.env_example_issues(
        text, {n: config.CONFIG_ENV_VARS[n] for n in sorted(_scan_config_reads())}, config.CONFIG_SECRET_VARS
    )
    assert issues == [], [str(i) for i in issues]


def test_real_secret_variables_have_placeholder_values_only():
    parsed = rs.parse_env_example((ROOT / ".env.example").read_text(encoding="utf-8"))
    for name in config.CONFIG_SECRET_VARS:
        assert name in parsed
        assert rs._is_placeholder_value(parsed[name]), name


def test_missing_variable_reported_by_name():
    text = _synthetic({}, skip={"RETRIEVAL_TOP_K"})
    issues = rs.env_example_issues(text, config.CONFIG_ENV_VARS, config.CONFIG_SECRET_VARS)
    assert [(i.kind, i.variable) for i in issues] == [("missing", "RETRIEVAL_TOP_K")]
    assert "RETRIEVAL_TOP_K" in str(issues[0])


def test_secret_with_real_looking_value_reported_by_name_without_value():
    text = _synthetic({"OPENROUTER_API_KEY": FAKE_KEY})
    issues = rs.env_example_issues(text, config.CONFIG_ENV_VARS, config.CONFIG_SECRET_VARS)
    assert [(i.kind, i.variable) for i in issues] == [("non_placeholder_secret", "OPENROUTER_API_KEY")]
    for issue in issues:
        assert FAKE_KEY not in str(issue)
        assert FAKE_KEY not in repr(issue)


def test_commented_optional_variable_is_allowed():
    text = _synthetic({}, skip={"RETRIEVAL_MIN_SCORE"}) + "\n# RETRIEVAL_MIN_SCORE=0.40\n"
    issues = rs.env_example_issues(text, config.CONFIG_ENV_VARS, config.CONFIG_SECRET_VARS)
    assert issues == []
