"""Unit tests for the clean-checkout rehearsal's command resolution (Requirement 24.5)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import rehearse_clean_checkout as rc  # noqa: E402


def _ctx(tmp_path: Path) -> rc.Context:
    return rc.Context(tmp_path, {"PATH": os.environ.get("PATH", "")}, tmp_path / ".venv", 1, 1, 1)


def test_python_before_activation_is_the_running_interpreter(tmp_path):
    assert rc._resolve(["python", "-m", "venv", ".venv"], _ctx(tmp_path))[0] == sys.executable


def test_python_after_activation_is_the_venv_interpreter_by_absolute_path(tmp_path):
    ctx = _ctx(tmp_path)
    exe = rc._venv_bin(ctx.venv) / ("python.exe" if rc.IS_WINDOWS else "python")
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"")
    rc._activate(ctx)
    # A bare "python" would be looked up in the parent's PATH on Windows, not the venv's.
    assert rc._resolve(["python", "-m", "src.api"], ctx) == [str(exe), "-m", "src.api"]
