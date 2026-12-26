"""Run commands and short Python snippets in a subprocess with a timeout.

Used by the service layer (pytest runs, "Try it") and by the lessons (runnable snippets, "predict" answers).
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from dataclasses import dataclass

from gymlib.loader import ROOT

SNIPPET_TIMEOUT_S = float(os.environ.get("GYM_TRY_TIMEOUT", "10"))
MAX_SNIPPET_CHARS = 20000


@dataclass
class ProcResult:
    returncode: int
    stdout: str = ""
    timed_out: bool = False


def run_process(cmd: list[str], env: dict | None = None, capture: bool = True, timeout=None) -> ProcResult:
    """Run a command in its own process group, so a timeout kills everything it started."""
    proc = subprocess.Popen(
        cmd,
        cwd=ROOT,
        env=env,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
        start_new_session=True,
    )

    def kill() -> None:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    try:
        out, _ = proc.communicate(timeout=timeout)
        return ProcResult(proc.returncode, out or "")
    except subprocess.TimeoutExpired:
        kill()
        out, _ = proc.communicate()
        return ProcResult(-9, out or "", timed_out=True)
    except KeyboardInterrupt:
        kill()
        raise


def snippet_env() -> dict:
    """The environment of a small program of a lesson. One thread: a program on arrays of a few cells gains nothing
    from more, and several of them often run at the same time."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env.setdefault(name, "1")
    return env


_MARKER = "\x1eGYM-RESULT\x1e"

# Runs the snippet as a script named "<lesson>" and reports stdout plus a traceback limited to the snippet's own lines.
_SNIPPET_RUNNER = r"""
import contextlib, io, json, linecache, sys, traceback

source = sys.argv[1]
linecache.cache["<lesson>"] = (len(source), None, source.splitlines(True), "<lesson>")
buf = io.StringIO()
res = {"ok": True, "error": ""}
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    try:
        exec(compile(source, "<lesson>", "exec"), {"__name__": "__main__"})
    except SystemExit as exc:
        if exc.code not in (None, 0):
            res["ok"] = False
            res["error"] = f"SystemExit: {exc.code}"
    except BaseException as exc:
        res["ok"] = False
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == "<lesson>"]
        head = "Traceback (most recent call last):\n" + "".join(traceback.format_list(frames)) if frames else ""
        res["error"] = head + "".join(traceback.format_exception_only(type(exc), exc))
res["stdout"] = buf.getvalue()[-20000:]
sys.__stdout__.write("\x1eGYM-RESULT\x1e" + json.dumps(res) + "\n")
"""


def run_snippet(source: str, timeout: float | None = None, hash_seed: str | None = None, lang: str = "python") -> dict:
    """Run a few lines of Python, or a whole program in C++ or Rust. Returns {ok, stdout, error, timed_out, timeout_s}."""
    timeout = SNIPPET_TIMEOUT_S if timeout is None else timeout
    base = {"ok": False, "stdout": "", "error": "", "timed_out": False, "timeout_s": timeout}
    if len(source) > MAX_SNIPPET_CHARS:
        return {**base, "error": "That snippet is too long."}
    if lang != "python":
        from gymlib.bridge import program  # only needed for the compiled languages

        return program.run(source, lang, timeout)
    env = snippet_env()
    if hash_seed is not None:
        env["PYTHONHASHSEED"] = hash_seed
    proc = run_process([sys.executable, "-c", _SNIPPET_RUNNER, source], env=env, timeout=timeout)
    if proc.timed_out:
        return {**base, "timed_out": True, "stdout": proc.stdout[-20000:]}
    if _MARKER in proc.stdout:
        before, _, after = proc.stdout.rpartition(_MARKER)
        result = json.loads(after.strip().splitlines()[0])
        if before.strip():  # output written around the capture
            result["stdout"] = before + result.get("stdout", "")
        return {**base, **result}
    return {**base, "error": proc.stdout[-5000:] or "The run crashed without output."}
