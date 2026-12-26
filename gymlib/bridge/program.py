"""Whole C++ and Rust programs: the runnable snippets and the questions of the lessons, and the code in their text."""

from __future__ import annotations

import os
import re
import signal
import subprocess
import threading
from pathlib import Path

from gymlib import langs
from gymlib.bridge import build
from gymlib.bridge.worker import read_report
from gymlib.loader import ROOT

MAX_OUTPUT = 200_000  # bytes read from a program; one that prints more is stopped
# What a program is told to do before its own first line: print line by line, so nothing is lost when it crashes.
_CPP_START = '#include "gym.hpp"\nstatic const int gym_lines_ = std::setvbuf(stdout, nullptr, _IOLBF, 0);\n#line 1 "program.cpp"\n'
_SIGNALS = {
    signal.SIGSEGV: "it used memory that is not its own, or the recursion is too deep",
    signal.SIGBUS: "it used memory that is not its own, or the recursion is too deep",
    signal.SIGTRAP: "it did something that C++ leaves undefined (an index out of range, an overflow, a null pointer)",
    signal.SIGILL: "it did something that C++ leaves undefined (an index out of range, an overflow, a null pointer)",
    signal.SIGABRT: "it gave up (abort)",
    signal.SIGFPE: "it divided by zero",
}


def _source(text: str, lang: str) -> str:
    return _CPP_START + text + "\n" if lang == "cpp" else text + "\n"


def _capped(cmd: list[str], timeout: float, env: dict | None = None) -> tuple[int, str, str, bool]:
    """(exit code, stdout, stderr, timed out). Output beyond MAX_OUTPUT ends the program."""
    p = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, start_new_session=True)
    got = {"out": b"", "err": b""}

    def read(name: str, pipe) -> None:
        got[name] = pipe.read(MAX_OUTPUT)
        if len(got[name]) == MAX_OUTPUT and pipe.read(1):
            p.kill()

    readers = [threading.Thread(target=read, args=a, daemon=True) for a in (("out", p.stdout), ("err", p.stderr))]
    for r in readers:
        r.start()
    timed_out = False
    try:
        p.wait(timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        p.kill()
        p.wait()
    for r in readers:
        r.join(5)
    p.stdout.close()
    p.stderr.close()
    return p.returncode, got["out"].decode(errors="replace"), got["err"].decode(errors="replace"), timed_out


def run(text: str, lang: str, timeout: float) -> dict:
    """Compile and run a program. Same result as runner.run_snippet: {ok, stdout, error, timed_out, timeout_s}."""
    base = {"ok": False, "stdout": "", "error": "", "timed_out": False, "timeout_s": timeout}
    try:
        exe = build.program(_source(text, lang), lang)
    except (build.CompileError, langs.ToolchainError) as exc:
        return {**base, "error": str(exc)}
    code, out, err, timed_out = _capped([str(exe)], timeout)
    if timed_out:
        return {**base, "stdout": out[-20000:], "timed_out": True}
    if code == 0:
        return {**base, "ok": True, "stdout": (out + err)[-20000:]}
    if len(out) + len(err) >= MAX_OUTPUT:
        return {**base, "stdout": out[:1000] + "...\n", "error": "The program was stopped: it prints more than anybody can read. Is there a loop that never ends?"}
    return {**base, "stdout": out[-20000:], "error": _why(text, lang, code, err)}


def _why(text: str, lang: str, code: int, err: str) -> str:
    if lang == "rust":
        err = re.sub(r"^thread '(\w+)'(?: \(\d+\))? panicked at ", r"thread '\1' panicked at ", err.strip(), flags=re.M)
        err = re.sub(r"\n?note: run with `RUST_BACKTRACE.*", "", err)
        if "has overflowed its stack" in err:
            return "The program was stopped: the recursion is too deep (the stack is full)."
        return err or f"The program was stopped (code {code})."
    if code > 0:
        return err.strip() or f"The program ended with code {code}."
    if "uncaught exception" in err:
        return err.strip().splitlines()[-1]
    what = None
    try:
        checked = build.program(_source(text, lang), lang, checked=True)
        env = dict(os.environ, ASAN_OPTIONS="handle_abort=1:detect_leaks=0:color=never", UBSAN_OPTIONS="print_stacktrace=1:color=never")
        what = read_report(_capped([str(checked)], 20, env)[2], Path("program.cpp"))
    except build.CompileError:
        pass
    return f"The program was stopped: {what or _SIGNALS.get(-code, f'signal {-code}')}."


# ----------------------------------------------------------------------------- code in the text of a lesson


def _as_programs(code: str, lang: str) -> list[str]:
    """How a piece of code may be meant: a program, or definitions without a main, or the inside of a function."""
    if re.search(r"\bmain\s*\(", code):
        return [code]
    if lang == "rust":
        return [f"#![crate_type = \"lib\"]\n{code}", f"#![crate_type = \"lib\"]\npub fn gym_part() {{\n{code}\n}}"]
    return [code, f"void gym_part() {{\n{code}\n}}"]


def fence_problem(code: str, lang: str, info: list[str]) -> str | None:
    """What is wrong with a ```cpp or ```rust block of a lesson. Its other words say what it is: `part` (a fragment,
    not checked), `fails` (must not compile; `fails E0382` names the error of rustc), otherwise it must compile."""
    if "part" in info:
        return None
    errors = []
    for text in _as_programs(code, lang):
        err = build.check(_source(text, lang), lang)
        if err is None:
            return "it compiles, but the block says `fails`" if "fails" in info else None
        errors.append(err)
    wanted = next((w for w in info if re.fullmatch(r"E\d{4}", w)), None)
    if "fails" in info:
        return None if not wanted or any(wanted in e for e in errors) else f"it fails, but not with {wanted}: {errors[-1].splitlines()[0]}"
    return "it does not compile; fix it, or tag it `part` or `fails`: " + " / ".join(next((x for x in e.splitlines() if "error" in x), e) for e in errors)
