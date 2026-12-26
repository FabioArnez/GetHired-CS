"""The process that runs a compiled answer: start it, send it calls, notice when it crashes or never answers."""

from __future__ import annotations

import os
import re
import select
import signal
import struct
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

U32 = struct.Struct("=I")
CALL_LIMIT_S = float(os.environ.get("GYM_CALL_TIMEOUT", "10"))
JOURNAL_BYTES = 64 << 20  # calls remembered so that a crash can be repeated in the checked build
OK, FAILED, CALLBACK, UNWRITTEN, OUT_OF_RANGE, INVALID = range(6)


class AnswerError(Exception):
    """The learner's program crashed, never answered, or threw. The message says what happened."""


class LookupFailure(IndexError, KeyError, AnswerError):
    """std::out_of_range, or an empty Option where Python raises IndexError or KeyError."""

    __str__ = Exception.__str__  # KeyError would print the message in quotes


class InvalidArgument(ValueError, AnswerError):
    """std::invalid_argument."""


for _error in (AnswerError, LookupFailure, InvalidArgument):
    _error.__module__ = "builtins"  # so that a report starts with "AnswerError:", not with the name of this file


class Process:
    def __init__(self, exe: Path, stderr=None, env: dict | None = None) -> None:
        calls, self.w = os.pipe()
        self.r, answers = os.pipe()
        try:
            self.p = subprocess.Popen([str(exe), str(calls), str(answers)], pass_fds=(calls, answers), stdin=subprocess.DEVNULL, stderr=stderr, env=env)
        finally:
            os.close(calls)
            os.close(answers)

    def write(self, data: bytes) -> bool:
        view = memoryview(U32.pack(len(data)) + data)
        try:
            while view:
                view = view[os.write(self.w, view) :]
            return True
        except BrokenPipeError:
            return False

    def read(self, deadline: float) -> bytes | None:
        """One message; None if the program ended. Raises TimeoutError."""
        head = self._exactly(4, deadline)
        return None if head is None else self._exactly(U32.unpack(head)[0], deadline)

    def _exactly(self, n: int, deadline: float) -> bytes | None:
        chunks = []
        while n:
            if not select.select([self.r], [], [], max(0.0, deadline - REAL_CLOCK()))[0]:
                raise TimeoutError
            chunk = os.read(self.r, min(n, 1 << 20))
            if not chunk:
                return None
            chunks.append(chunk)
            n -= len(chunk)
        return b"".join(chunks)

    def stop(self) -> int:
        """Close the pipes and end the program. Its exit code (negative: the signal)."""
        for fd in (self.w, self.r):
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            return self.p.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            self.p.kill()
            return self.p.wait()


REAL_CLOCK = time.monotonic  # the plugin gives the tests a clock that leaves the bridge out; this is the real one


class Worker:
    """Runs one answer. Objects of the learner's classes live in its process, so it is only replaced between tests."""

    def __init__(self, exe: Path, explain: Callable[[list], str | None], shorten: Callable[[str], str]) -> None:
        self.exe, self._explain, self._shorten = exe, explain, shorten
        self.process: Process | None = None
        self.journal: list[bytes] = []
        self.journal_size = 0
        self.generation = 0  # grows with every new process: objects of an older one are gone
        self.kept_id = 0
        self.kept: list | None = None
        self.limit = CALL_LIMIT_S

    def fresh(self) -> None:
        """End the process; the next call starts a new one."""
        if self.process is not None:
            self.process.stop()
            self.process = None
        self.journal, self.journal_size, self.kept = [], 0, None

    def _remember(self, data: bytes) -> None:
        self.journal_size += len(data)
        if self.journal_size <= JOURNAL_BYTES:
            self.journal.append(data)

    def ensure(self) -> None:
        """Start the program if it is not running (before the arguments are encoded: they may name kept lists)."""
        if self.process is None:
            self.generation += 1
            self.journal, self.journal_size, self.kept = [], 0, None
            self.process = Process(self.exe)

    def ask(self, request: bytes, on_callback: Callable[[bytes], bytes]) -> bytes:
        __tracebackhide__ = True
        deadline = REAL_CLOCK() + self.limit
        message = request
        while True:
            self._remember(message)
            answer = None
            if self.process.write(message):
                try:
                    answer = self.process.read(deadline)
                except TimeoutError:
                    self.process.p.kill()
                    self.fresh()
                    limit, self.limit = self.limit, min(self.limit, 2.0)  # the other tests need not wait as long
                    raise AnswerError(f"your code did not finish within {limit:.0f} s on this call: an endless loop, or far too slow?") from None
            if answer is None:
                raise self._crashed()
            status, body = answer[0], answer[1:]
            if status == OK:
                return body
            if status == CALLBACK:
                message = on_callback(body)
                continue
            text = self._shorten(body.decode(errors="replace"))
            if status == UNWRITTEN:
                raise NotImplementedError("this part of the stub is not written yet")
            if status == OUT_OF_RANGE:
                raise LookupFailure(f"out_of_range: {text}")
            if status == INVALID:
                raise InvalidArgument(f"invalid_argument: {text}")
            raise AnswerError(f"your code stopped with: {text}")

    def _crashed(self) -> AnswerError:
        code = self.process.stop()
        self.process = None
        journal = self.journal if self.journal_size <= JOURNAL_BYTES else None
        reason = None
        if journal:
            try:
                reason = self._explain(journal)
            except Exception:  # the explanation is a courtesy: never let it hide the crash itself
                reason = None
        if reason is None:
            name = signal.Signals(-code).name if code < 0 else f"exit code {code}"
            reason = {"SIGSEGV": "it used memory it may not (a null or dangling pointer, or recursion that is too deep)",
                      "SIGBUS": "it used memory it may not (recursion that is too deep?)"}.get(name, name)
        self.fresh()
        return AnswerError(f"your program crashed: {reason}")


def explain_crash(checked: Path, source: Path, journal: list[bytes]) -> str | None:
    """Repeat the calls in a build that checks every memory access, and read what it reports."""
    env = dict(os.environ, ASAN_OPTIONS="handle_abort=1:handle_sigtrap=1:handle_segv=1:detect_leaks=0:color=never",
               UBSAN_OPTIONS="print_stacktrace=1:color=never")
    p = Process(checked, stderr=subprocess.PIPE, env=env)
    deadline = REAL_CLOCK() + 20
    try:
        for message in journal:
            if not p.write(message) or p.read(deadline) is None:
                break
    except TimeoutError:
        p.p.kill()
    try:
        _, err = p.p.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        p.p.kill()
        _, err = p.p.communicate()
    p.stop()
    return read_report(err.decode(errors="replace"), source)


_KINDS = {
    "heap-buffer-overflow": "it read or wrote past the end of an array",
    "container-overflow": "it read or wrote past the end of a container",
    "stack-buffer-overflow": "it read or wrote past the end of a local array",
    "heap-use-after-free": "it used memory after it was freed (a dangling pointer or iterator)",
    "stack-overflow": "the recursion is too deep (the stack is full)",
    "attempting double-free": "it freed the same memory twice",
    "stack-use-after-scope": "it used a local variable after its scope had ended",
    "SEGV": "it used a pointer that does not point to anything",
}


def read_report(text: str, source: Path) -> str | None:
    """One sentence, with the line of the learner's file, from the output of clang's checkers."""
    what = None
    if m := re.search(r"runtime error: (.+)", text):
        what = re.sub(r" of type '[^']*'$", "", m[1].strip())
    elif m := re.search(r"[Aa]ssertion .*? failed: (.+)", text):
        what = m[1].strip()
    elif m := re.search(r"ERROR: AddressSanitizer: ([\w-]+(?: double-free)?)", text):
        what = _KINDS.get(m[1], m[1])
    if what is None:
        return None
    line = re.search(rf"{re.escape(source.name)}:(\d+)", text)
    return what + (f" (line {line[1]} of {source.name})" if line else "")
