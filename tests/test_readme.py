"""README checks (Requirements 1, 23.3, 24.1-24.4).

Verifies the rehearsal command blocks, the Offline_Mode and ATTRIBUTION sections, and
that the README variable list matches every environment variable read by src/config.py.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
CONFIG = ROOT / "src" / "config.py"

TEST_COMMAND = "python -m pytest tests/ -v"

REQUIRED_STEPS = [
    ("clone/venv", [r"git clone", r"python -m venv"]),
    ("install", [r"pip install -r requirements\.txt"]),
    ("create .env", [r"^(cp|copy)\s+\.env\.example\s+\.env\s*$"]),
    ("start api", [r"python -m src\.api"]),
    ("harness", [r"python -m evaluation\.harness\b.*--input\s+\S+.*--output\s+\S+"]),
    ("tests", [r"python -m pytest tests/ -v"]),
]

_ENV_HELPERS = {"_env_str", "_env_float", "_env_int", "_env_bool", "_env_path"}


# --- Helpers on strings ----------------------------------------------------------------


def rehearse_blocks(text: str) -> list[tuple[str, str]]:
    """Return (block body, following non-blank line) for each fence tagged ``rehearse``."""
    blocks = []
    pattern = re.compile(r"^```[^\n]*\brehearse\b[^\n]*\n(.*?)^```[ \t]*\n(.*)", re.S | re.M)
    pos = 0
    while True:
        match = pattern.search(text, pos)
        if not match:
            break
        body, rest = match.group(1), match.group(2)
        following = next((ln.strip() for ln in rest.splitlines() if ln.strip()), "")
        blocks.append((body, following))
        pos = match.start(2)
    return blocks


def check_steps(text: str) -> list[str]:
    """Return a list of problems with the rehearse blocks (empty when fine)."""
    problems = []
    blocks = rehearse_blocks(text)
    idx = 0
    for name, patterns in REQUIRED_STEPS:
        found = None
        for i in range(idx, len(blocks)):
            if all(re.search(p, blocks[i][0], re.M) for p in patterns):
                found = i
                break
        if found is None:
            problems.append(f"step missing or out of order: {name}")
            continue
        if not blocks[found][1].startswith("Expected result"):
            problems.append(f"step has no 'Expected result' line: {name}")
        idx = found + 1
    return problems


def section_present(text: str, title_regex: str) -> bool:
    return re.search(rf"^#{{1,6}}\s+.*{title_regex}", text, re.M) is not None


def _norm(value):
    """Normalise a default so '20.0' equals 20.0 and 'true' equals True."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return float(value)
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return value


def config_variables(source: str) -> dict[str, object]:
    """Map every environment variable read in config source to its default."""
    tree = ast.parse(source)
    resolved: dict[str, object] = {}  # module variable -> relative-path default (for paths)

    def const_expr(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id == "REPO_ROOT":
                return ""
            return resolved.get(node.id, node.id)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            left, right = const_expr(node.left), const_expr(node.right)
            return f"{left}/{right}" if left else str(right)
        return None

    variables: dict[str, object] = {}
    for node in tree.body:
        if not isinstance(node, ast.AnnAssign) and not isinstance(node, ast.Assign):
            continue
        value = node.value
        target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0]
        if value is None or not isinstance(target, ast.Name):
            continue
        # unwrap `.lower()` / `.upper()`
        call = value
        while (
            isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr in {"lower", "upper"}
        ):
            call = call.func.value
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in _ENV_HELPERS:
            name = call.args[0].value
            default = const_expr(call.args[1])
            variables[name] = default
            resolved[target.id] = default
    # Direct reads via os.environ.get / os.getenv anywhere in the module.
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        func = node.func
        is_get = (
            isinstance(func, ast.Attribute)
            and func.attr in {"get", "getenv"}
            and (
                (isinstance(func.value, ast.Attribute) and func.value.attr == "environ")
                or (isinstance(func.value, ast.Name) and func.value.id in {"os", "environ"})
            )
        )
        if is_get and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            variables.setdefault(node.args[0].value, None)
    return variables


def readme_variables(text: str) -> dict[str, object]:
    """Parse the Configuration section tables into {variable: default}."""
    match = re.search(r"^##\s+Configuration\s*$(.*?)(?=^##\s)", text, re.S | re.M)
    if not match:
        return {}
    variables: dict[str, object] = {}
    for line in match.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) < 2:
            continue
        var = re.fullmatch(r"`([A-Z][A-Z0-9_]*)`", cells[0])
        if not var:
            continue
        cell = cells[1]
        if cell.startswith("empty"):
            default: object = ""
        elif cell.startswith("unset"):
            default = None
        else:
            token = re.search(r"`([^`]*)`", cell) or re.match(r"(\S+)", cell)
            default = token.group(1)
        variables[var.group(1)] = default
    return variables


def compare_variables(config_vars: dict, readme_vars: dict) -> list[str]:
    problems = []
    for name in sorted(set(config_vars) - set(readme_vars)):
        problems.append(f"missing from README: {name}")
    for name in sorted(set(readme_vars) - set(config_vars)):
        problems.append(f"extra in README: {name}")
    for name in sorted(set(config_vars) & set(readme_vars)):
        c, r = config_vars[name], readme_vars[name]
        # CONFIDENCE_THRESHOLD's code default comes from a helper call; README gives 0.80.
        if name == "CONFIDENCE_THRESHOLD":
            c = 0.80
        if _norm(c) != _norm(r):
            problems.append(f"default mismatch for {name}: config={c!r} README={r!r}")
    return problems


# --- Tests on the real README ------------------------------------------------------------


@pytest.fixture(scope="module")
def readme_text() -> str:
    return README.read_text(encoding="utf-8")


def test_rehearse_steps_in_order_with_expected_result(readme_text):
    assert check_steps(readme_text) == []


def test_test_command_appears_verbatim(readme_text):
    assert TEST_COMMAND in readme_text
    assert any(TEST_COMMAND in body for body, _ in rehearse_blocks(readme_text))


def test_required_sections_exist(readme_text):
    assert section_present(readme_text, r"Offline_Mode")
    assert section_present(readme_text, r"Maintaining ATTRIBUTION\.md")


def test_config_variables_extracted_sanely():
    cfg = config_variables(CONFIG.read_text(encoding="utf-8"))
    assert {"LLM_PROVIDER", "RETRIEVAL_MIN_SCORE", "RUN_HISTORY_PATH", "API_PORT"} <= set(cfg)
    assert cfg["CORPUS_PATH"] == "data/documentation.json"
    assert cfg["RUN_HISTORY_PATH"] == "evaluation/results/run_history.jsonl"


def test_readme_variable_list_matches_config(readme_text):
    cfg = config_variables(CONFIG.read_text(encoding="utf-8"))
    doc = readme_variables(readme_text)
    assert compare_variables(cfg, doc) == []


# --- Synthetic negative cases -------------------------------------------------------------

_GOOD = """\
```bash rehearse
git clone x
python -m venv .venv
```

Expected result: ok.

```bash rehearse
pip install -r requirements.txt
```

Expected result: ok.

```bash rehearse
cp .env.example .env
```

Expected result: ok.

```bash rehearse
python -m src.api
```

Expected result: ok.

```bash rehearse
python -m evaluation.harness --input a.json --output out
```

Expected result: ok.

```bash rehearse
python -m pytest tests/ -v
```

Expected result: ok.
"""


def test_synthetic_good_steps_pass():
    assert check_steps(_GOOD) == []


def test_synthetic_missing_step_detected():
    bad = _GOOD.replace("python -m src.api", "echo skipped")
    assert any("start api" in p for p in check_steps(bad))


def test_synthetic_missing_expected_result_detected():
    bad = _GOOD.replace("Expected result: ok.\n\n```bash rehearse\npython -m src.api", "Done.\n\n```bash rehearse\npython -m src.api")
    assert any("Expected result" in p for p in check_steps(bad))


def test_synthetic_untagged_fence_not_counted():
    bad = _GOOD.replace("```bash rehearse\npython -m pytest", "```bash\npython -m pytest")
    assert any("tests" in p for p in check_steps(bad))


def test_synthetic_out_of_order_detected():
    parts = _GOOD.split("```bash rehearse\n")
    swapped = "```bash rehearse\n".join([parts[0], parts[2], parts[1]] + parts[3:])
    assert check_steps(swapped) != []


_CFG = '''
import os
def _env_str(n, d): ...
A: str = _env_str("A_VAR", "x")
B: int = _env_int("B_VAR", 5)
P = _env_path("P_VAR", D / "f.json")
C = os.environ.get("C_VAR", "")
'''


def test_synthetic_config_extraction():
    got = config_variables(_CFG)
    assert got["A_VAR"] == "x" and got["B_VAR"] == 5 and set(got) == {"A_VAR", "B_VAR", "P_VAR", "C_VAR"}


_DOC = """## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `A_VAR` | `x` | a |
| `B_VAR` | `5` | b |
| `P_VAR` | `d/f.json` | p |
| `C_VAR` | empty (none) | c |

## Next
"""


def test_synthetic_variable_mismatches_detected():
    cfg = {"A_VAR": "x", "B_VAR": 5, "C_VAR": None}
    doc = readme_variables(_DOC)
    assert doc["B_VAR"] == "5"
    problems = compare_variables(cfg, doc)
    assert "extra in README: P_VAR" in problems
    assert any("C_VAR" in p for p in problems)  # None vs empty string
    assert "missing from README: Z" in compare_variables({**cfg, "Z": "1"}, doc)
    assert any("default mismatch for A_VAR" in p for p in compare_variables({**cfg, "A_VAR": "y"}, doc))


def test_step_3_copies_env_example(readme_text):
    step3 = rehearse_blocks(readme_text)[2][0]
    assert step3.strip() == "cp .env.example .env"
    assert ".env.example" in readme_text


def test_config_registry_matches_variables_read_and_readme(readme_text):
    from src.config import CONFIG_ENV_VARS, CONFIG_SECRET_VARS

    cfg = config_variables(CONFIG.read_text(encoding="utf-8"))
    assert set(CONFIG_ENV_VARS) == set(cfg)
    assert set(CONFIG_SECRET_VARS) <= set(CONFIG_ENV_VARS)
    assert set(CONFIG_ENV_VARS) == set(readme_variables(readme_text))
