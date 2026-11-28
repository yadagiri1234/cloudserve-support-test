"""Clean-checkout rehearsal (Requirements 1.1, 1.2, 1.5, 1.6, 15.4, 18.1, 24.5, 24.6).

Clones the repository into a temporary directory, extracts the fenced command blocks tagged
``rehearse`` from README.md in order, and runs them in a fresh virtual environment with
no ``.env`` of its own (step 3 copies the committed ``.env.example``, which holds only
placeholders) and blank API keys (Offline_Mode). Stops at the first failing step, exits non-zero
naming it, and appends a dated entry to ``docs/rehearsal_log.md``.

Special handling of README commands (cross-platform, no shell needed):
* ``git clone <repository-url> ...``  -> the script clones the source itself.
* ``cd ...``                          -> ignored (every command runs in the clone).
* ``. .venv/bin/activate`` and friends -> the venv's bin/Scripts dir is prepended to PATH.
* ``cat > FILE <<'TAG' ... TAG``      -> the heredoc is written to FILE by Python.
* ``cp SRC DST`` / ``copy SRC DST``   -> copied inside the clone by Python.
* ``python -m src.api``               -> started in the background on a free port (API_PORT),
                                         ``/health`` is polled, then the server is stopped.

Usage: ``python scripts/rehearse_clean_checkout.py [SOURCE] [--dry-run] [--log PATH]``.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG = REPO_ROOT / "docs" / "rehearsal_log.md"
LOG_HEADER = (
    "# Clean-checkout rehearsal log\n\n"
    "Appended by `scripts/rehearse_clean_checkout.py` (Requirement 24.6). Each entry records the "
    "commit rehearsed and the pass/fail result of every README step.\n"
)
HEREDOC_RE = re.compile(r"^cat\s*>\s*(\S+)\s*<<\s*'?\"?(\w+)'?\"?\s*$")
ACTIVATE_RE = re.compile(r"^(\.|source)\s+\S*activate\S*$")
IS_WINDOWS = os.name == "nt"


@dataclass
class Step:
    index: int
    title: str
    lines: list[str]

    @property
    def label(self) -> str:
        return f"Step {self.index}: {self.title}"


@dataclass
class Result:
    step: Step
    status: str  # pass | fail | skipped
    detail: str = ""


@dataclass
class Context:
    clone: Path
    env: dict[str, str]
    venv: Path
    timeout: int
    install_timeout: int
    api_timeout: int
    active: bool = False
    notes: list[str] = field(default_factory=list)


def extract_steps(readme_text: str) -> list[Step]:
    """Return fenced blocks tagged ``rehearse`` in README order, titled by the preceding heading."""
    steps: list[Step] = []
    title = "(untitled)"
    in_block = False
    tagged = False
    buf: list[str] = []
    for raw in readme_text.splitlines():
        line = raw.rstrip("\r")
        if not in_block:
            if line.startswith("#"):
                title = line.lstrip("#").strip()
            elif line.startswith("```"):
                info = line[3:].split()
                in_block, tagged, buf = True, "rehearse" in info[1:], []
        elif line.startswith("```"):
            in_block = False
            if tagged:
                steps.append(Step(len(steps) + 1, title, [b for b in buf if b.strip()]))
        else:
            buf.append(line)
    return steps


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _venv_bin(venv: Path) -> Path:
    return venv / ("Scripts" if IS_WINDOWS else "bin")


def _activate(ctx: Context) -> None:
    ctx.env["VIRTUAL_ENV"] = str(ctx.venv)
    ctx.env["PATH"] = str(_venv_bin(ctx.venv)) + os.pathsep + ctx.env["PATH"]
    ctx.env.pop("PYTHONHOME", None)
    ctx.active = True


def _resolve(argv: list[str], ctx: Context) -> list[str]:
    if argv[0] in ("python", "python3", "py"):
        if not ctx.active:
            return [sys.executable, *argv[1:]]  # interpreter that runs the script
        # Resolve against the activated PATH explicitly: on Windows, CreateProcess searches the
        # parent's directory and PATH, not env["PATH"], so a bare "python" would not be the venv's.
        venv_python = _venv_bin(ctx.venv) / ("python.exe" if IS_WINDOWS else "python")
        found = str(venv_python) if venv_python.exists() else shutil.which(argv[0], path=ctx.env["PATH"])
        return [found or argv[0], *argv[1:]]
    found = shutil.which(argv[0], path=ctx.env["PATH"])
    return [found or argv[0], *argv[1:]]


def _run(argv: list[str], ctx: Context, timeout: int) -> None:
    cmd = _resolve(argv, ctx)
    print(f"    $ {' '.join(argv)}", flush=True)
    try:
        proc = subprocess.run(cmd, cwd=ctx.clone, env=ctx.env, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"timed out after {timeout}s: {' '.join(argv)}") from exc
    except OSError as exc:
        raise RuntimeError(f"cannot run {argv[0]}: {exc}") from exc
    if proc.returncode != 0:
        raise RuntimeError(f"exit status {proc.returncode}: {' '.join(argv)}")


def _start_and_probe_api(argv: list[str], ctx: Context) -> None:
    port = _free_port()
    env = dict(ctx.env, API_PORT=str(port), API_HOST="127.0.0.1")
    cmd = _resolve(argv, ctx)
    print(f"    $ {' '.join(argv)}   (background, API_PORT={port}, probing /health)", flush=True)
    proc = subprocess.Popen(cmd, cwd=ctx.clone, env=env)
    url = f"http://127.0.0.1:{port}/health"
    deadline = time.monotonic() + ctx.api_timeout
    try:
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"API exited early with status {proc.returncode}")
            try:
                with urllib.request.urlopen(url, timeout=3) as resp:
                    if resp.status == 200:
                        print(f"    /health answered 200: {resp.read(300).decode('utf-8', 'replace')}")
                        return
            except OSError:
                time.sleep(1)
        raise RuntimeError(f"/health did not answer within {ctx.api_timeout}s")
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=15)


def run_step(step: Step, ctx: Context, source: str, skip_install: bool) -> None:
    lines = step.lines
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line or line.startswith("#"):
            continue
        m = HEREDOC_RE.match(line)
        if m:
            target, tag = m.group(1), m.group(2)
            body: list[str] = []
            while i < len(lines) and lines[i].strip() != tag:
                body.append(lines[i])
                i += 1
            i += 1  # closing tag
            (ctx.clone / target).write_text("\n".join(body) + "\n", encoding="utf-8")
            print(f"    wrote {target} ({len(body)} lines)")
            continue
        if ACTIVATE_RE.match(line):
            _activate(ctx)
            continue
        argv = shlex.split(line)
        if argv[0] == "cd":
            continue
        if argv[:2] == ["git", "clone"]:
            continue  # the clone was performed by the script before step 1
        if argv[0] in ("cp", "copy") and len(argv) == 3:
            shutil.copyfile(ctx.clone / argv[1], ctx.clone / argv[2])
            print(f"    copied {argv[1]} to {argv[2]}")
            continue
        if argv[:3] == ["python", "-m", "src.api"]:
            _start_and_probe_api(argv, ctx)
            continue
        if "pip" in argv[:3] and "install" in argv:
            if skip_install:
                print("    --skip-install: not running pip install (local sanity only)")
                continue
            _run(argv, ctx, ctx.install_timeout)
            continue
        _run(argv, ctx, ctx.timeout)


def _git(args: list[str], cwd: Path | None = None) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout.strip()


def format_log_entry(source: str, commit: str, results: list[Result], failed: Result | None,
                     when: _dt.datetime, notes: list[str]) -> str:
    verdict = "FAIL" if failed else "PASS"
    out = [f"\n## {when:%Y-%m-%d %H:%M:%S} UTC - {verdict}\n",
           f"- Commit: `{commit}`", f"- Source: `{source}`"]
    out += [f"- Note: {n}" for n in notes]
    if failed:
        out.append(f"- Failing step: {failed.step.label} ({failed.detail})")
    out.append("")
    out += [f"- {r.step.label}: **{r.status}**" + (f" ({r.detail})" if r.detail and r.status == "fail" else "")
            for r in results]
    return "\n".join(out) + "\n"


def append_log(path: Path, entry: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(LOG_HEADER, encoding="utf-8")
    with path.open("a", encoding="utf-8") as fh:
        fh.write(entry)


def _site_packages(root: Path) -> list[str]:
    return [str(p) for p in list((root / ".venv").glob("Lib/site-packages"))
            + list((root / ".venv").glob("lib/python*/site-packages"))]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", nargs="?", default=str(REPO_ROOT), help="repository path or URL (default: this repo)")
    ap.add_argument("--dry-run", action="store_true", help="list the steps without executing or logging")
    ap.add_argument("--log", default=None, help=f"rehearsal log path (default {DEFAULT_LOG})")
    ap.add_argument("--timeout", type=int, default=900, help="per-command timeout in seconds")
    ap.add_argument("--install-timeout", type=int, default=5400,
                    help="timeout for pip install, seconds (torch on Windows can take over an hour)")
    ap.add_argument("--api-timeout", type=int, default=180, help="seconds to wait for /health")
    ap.add_argument("--skip-install", action="store_true",
                    help="local sanity only: skip pip install and reuse the source repo .venv site-packages")
    ap.add_argument("--keep", action="store_true", help="keep the temporary clone")
    args = ap.parse_args(argv)

    source_is_path = Path(args.source).exists()
    if args.dry_run:
        readme = Path(args.source) / "README.md" if source_is_path else None
        if readme is None or not readme.exists():
            print("dry-run needs a local source containing README.md", file=sys.stderr)
            return 2
        steps = extract_steps(readme.read_text(encoding="utf-8"))
        for s in steps:
            print(s.label)
            for ln in s.lines:
                print(f"    {ln}")
        print(f"{len(steps)} rehearse step(s); nothing executed.")
        return 0 if steps else 1

    log_path = Path(args.log) if args.log else DEFAULT_LOG
    write_log = not (args.skip_install and args.log is None)
    source = str(Path(args.source).resolve()) if source_is_path else args.source
    tmp = Path(tempfile.mkdtemp(prefix="rehearsal_"))
    clone = tmp / "cloudserve-support-triage"
    results: list[Result] = []
    failed: Result | None = None
    commit = "unknown"
    notes: list[str] = []
    try:
        try:
            _git(["clone", "--quiet", source, str(clone)])
            commit = _git(["rev-parse", "HEAD"], cwd=clone)
        except RuntimeError as exc:
            print(f"REHEARSAL FAILED: cannot clone {source}: {exc}", file=sys.stderr)
            return 1
        steps = extract_steps((clone / "README.md").read_text(encoding="utf-8"))
        if not steps:
            print("REHEARSAL FAILED: README.md has no `rehearse` command blocks", file=sys.stderr)
            return 1
        env = dict(os.environ)
        for key in ("OPENROUTER_API_KEY", "GROQ_API_KEY", "ADMIN_TOKEN"):
            env[key] = ""  # blank keys: Offline_Mode
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        if args.skip_install:
            sp = _site_packages(Path(source)) if source_is_path else []
            env["PYTHONPATH"] = os.pathsep.join(sp)
            notes.append("--skip-install used: NOT a valid clean-checkout rehearsal")
        ctx = Context(clone, env, clone / ".venv", args.timeout, args.install_timeout, args.api_timeout)
        for step in steps:
            if failed:
                results.append(Result(step, "skipped"))
                continue
            print(f"== {step.label}", flush=True)
            try:
                run_step(step, ctx, source, args.skip_install)
                results.append(Result(step, "pass"))
            except Exception as exc:  # noqa: BLE001 - any failure fails the step
                failed = Result(step, "fail", str(exc))
                results.append(failed)
                print(f"   FAILED: {exc}", file=sys.stderr)
        when = _dt.datetime.now(_dt.timezone.utc)
        if write_log:
            append_log(log_path, format_log_entry(source, commit, results, failed, when, notes))
            print(f"logged to {log_path}")
        if failed:
            print(f"REHEARSAL FAILED at {failed.step.label}: {failed.detail}", file=sys.stderr)
            return 1
        print(f"REHEARSAL PASSED: {len(results)} steps at commit {commit}")
        return 0
    finally:
        if args.keep:
            print(f"clone kept at {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
