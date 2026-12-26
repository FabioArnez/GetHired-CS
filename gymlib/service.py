"""The gym's operations, shared by the CLI (gym.py) and the web GUI (gymlib/webapp.py).

These functions return data and raise ServiceError; printing and exiting are the callers' job.
"""

from __future__ import annotations

import math
import hashlib
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from gymlib import cheatsheets as cs
from gymlib import state as st
from gymlib.catalog import EXERCISES, Exercise, find, gym_catalog, load_catalog, matches_track, track_name
from gymlib.langs import COMPILED, LANGS, PYTHON, ToolchainError
from gymlib.langs import parse as parse_lang
from gymlib.loader import ROOT
from gymlib.runner import ProcResult
from gymlib.runner import run_process as _run
from gymlib.stubs import StubError, split_solution

# Tests normally take 1–5 s; a learner's infinite loop must not hang the gym forever.
TEST_TIMEOUT_S = float(os.environ.get("GYM_TEST_TIMEOUT", "180"))
TRY_TIMEOUT_S = float(os.environ.get("GYM_TRY_TIMEOUT", "10"))
RUNNING_CLOCK_S = 12 * 3600  # a clock started more than 12 h ago is considered abandoned


class ServiceError(Exception):
    """An expected problem to show to the learner (unknown id, broken exercise, conflict...)."""


class Conflict(ServiceError):
    """The exercise file changed on disk since the caller loaded it."""


# ----------------------------------------------------------------------------- exercises and stubs


def get(ex_id: str, lang: str | None = None) -> Exercise:
    """An exercise by id: 'alg01' is the Python version, 'alg01@cpp' the C++ one. With `lang`, a bare id means the
    version in that language where there is one."""
    try:
        return find(ex_id, lang)
    except KeyError:
        raise ServiceError(f"No exercise with id {ex_id!r}") from None


def set_lang(name: str) -> dict:
    """Choose the language to work in. Raises ServiceError when it is unknown or its compiler is missing."""
    try:
        key = parse_lang(name)
    except KeyError:
        raise ServiceError(f"Unknown language {name!r}; choose one of: {', '.join(x.name for x in LANGS.values())}") from None
    state = st.load()
    if key == PYTHON:
        state.pop("lang", None)
    else:
        _toolchain(key)
        state["lang"] = key
    st.save(state)
    return language_view(state)


def _toolchain(lang: str) -> None:
    from gymlib import langs

    try:
        langs.compiler(lang)
    except ToolchainError as exc:
        raise ServiceError(str(exc)) from None


def language_view(state: dict | None = None) -> dict:
    """The language in use, and the ones to choose from."""
    active = st.lang(state if state is not None else st.load())
    return {"active": active, "name": LANGS[active].name, "all": [{"key": x.key, "name": x.name} for x in LANGS.values()]}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


_stub_cache: dict[str, tuple[int, str]] = {}


def stub_text(ex: Exercise) -> str:
    """The fresh stub of an exercise (cached until its solution file changes)."""
    mtime = ex.solution_path.stat().st_mtime_ns
    hit = _stub_cache.get(ex.id)
    if hit and hit[0] == mtime:
        return hit[1]
    try:
        text = ex.stub()
    except (StubError, ValueError) as exc:
        raise ServiceError(f"{ex.id} is broken (its solution file cannot produce a stub): {exc}") from exc
    _stub_cache[ex.id] = (mtime, text)
    return text


def is_untouched(ex: Exercise, text: str, state: dict) -> bool:
    """True if the file is a generated stub: the current one, or the one the gym wrote earlier."""
    try:
        if text == stub_text(ex):
            return True
    except ServiceError:
        pass
    return sha(text) == state.get("stubs", {}).get(ex.id)


def status(ex: Exercise, state: dict) -> str:
    """new | progress | solved | due | missing (stub not built) | broken."""
    if not ex.exercise_path.exists():
        return "missing" if ex.lang == PYTHON else "new"  # C++ and Rust stubs are written when they are first opened
    try:
        stub_text(ex)
    except ServiceError:
        return "broken"
    rec = state["exercises"].get(ex.id, {})
    untouched = is_untouched(ex, ex.exercise_path.read_text(), state)
    passes = rec.get("passes", [])
    if not passes:
        return "new" if untouched else "progress"
    if not untouched and passes[-1].get("hash") != st.file_hash(ex.exercise_path):
        return "progress"  # a redo in progress
    if ex.is_lesson:
        return "solved"  # lesson exercises are scaffolding: the lesson's questions come back, not its exercises
    due = st.due_date(rec, ex.minutes)
    return "due" if due and due <= st.now() else "solved"


def backup_attempt(ex: Exercise, state: dict) -> Path | None:
    if not ex.exercise_path.exists() or is_untouched(ex, ex.exercise_path.read_text(), state):
        return None
    stamp = st.now().strftime("%Y%m%d-%H%M%S")
    ext = LANGS[ex.lang].ext
    dest = st.ATTEMPTS_DIR / ex.id / f"{stamp}{ext}"
    n = 1
    while dest.exists():
        dest = dest.with_name(f"{stamp}-{n}{ext}")
        n += 1
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ex.exercise_path, dest)
    return dest


def write_stub(ex: Exercise, state: dict) -> None:
    """Write a fresh stub and remember its hash (the caller saves the state)."""
    text = stub_text(ex)
    ex.exercise_path.parent.mkdir(parents=True, exist_ok=True)
    ex.exercise_path.write_text(text)
    state.setdefault("stubs", {})[ex.id] = sha(text)


def ensure_file(ex: Exercise, state: dict) -> bool:
    """Create the exercise file from the stub if it does not exist yet. True if created."""
    if ex.exercise_path.exists():
        return False
    write_stub(ex, state)
    return True


def needs_attempt(ex: Exercise, state: dict) -> bool:
    """True while the file is still the empty stub, so running the tests would be pointless."""
    stub = stub_text(ex)
    return LANGS[ex.lang].unfinished in stub and is_untouched(ex, ex.exercise_path.read_text(), state)


def elapsed_seconds(rec: dict) -> int | None:
    started = rec.get("started")
    if not started:
        return None
    elapsed = (st.now() - datetime.fromisoformat(started)).total_seconds()
    return int(elapsed) if 0 <= elapsed < RUNNING_CLOCK_S else None


def hints_of(ex: Exercise) -> list[str]:
    try:
        return ex.hints()
    except (ValueError, SyntaxError) as exc:
        raise ServiceError(str(exc)) from exc


# ----------------------------------------------------------------------------- learner actions


def start(ex: Exercise, fresh: bool = False) -> dict:
    """Start (or keep) the clock; with fresh=True begin a redo from a clean stub."""
    stub_text(ex)  # fail early on a broken exercise
    state = st.load()
    backup = None
    if fresh:
        backup = backup_attempt(ex, state)
        write_stub(ex, state)
    else:
        ensure_file(ex, state)
    rec = st.record(state, ex.id)
    already = bool(rec["passes"]) and not fresh and rec["passes"][-1].get("hash") == st.file_hash(ex.exercise_path)
    if elapsed_seconds(rec) is not None and not fresh:
        clock = "running"
    else:
        rec["started"] = st.now().isoformat()
        rec.pop("mock_deadline", None)
        clock = "started"
    st.save(state)
    return {"backup": backup, "already_solved": already, "clock": clock, "started": datetime.fromisoformat(rec["started"])}


def reveal_hint(ex: Exercise) -> tuple[list[str], int]:
    """Reveal one more hint; returns (revealed hints, total number of hints)."""
    hints = hints_of(ex)
    if not hints:
        raise ServiceError(f"{ex.id} has no hints.")
    state = st.load()
    check_unlocked(ex, state, "Hints")
    rec = st.record(state, ex.id)
    n = min(rec.get("hints_seen", 0) + 1, len(hints))
    rec["hints_seen"] = n
    st.save(state)
    return hints[:n], len(hints)


def view_solution(ex: Exercise) -> str:
    """The reference solution. Counts as a peek unless you are reviewing a pass on this exact file."""
    state = st.load()
    check_unlocked(ex, state, "The reference solution")
    rec = st.record(state, ex.id)
    reviewing = (
        bool(rec["passes"])
        and not rec.get("started")
        and ex.exercise_path.exists()
        and rec["passes"][-1].get("hash") == st.file_hash(ex.exercise_path)
    )
    if not reviewing:
        rec["solution_seen"] = True
    st.save(state)
    return ex.solution_source()


def reset(ex: Exercise) -> Path | None:
    """Fresh stub for a redo; returns where the previous attempt was backed up (if anywhere)."""
    stub_text(ex)
    state = st.load()
    backup = backup_attempt(ex, state)
    write_stub(ex, state)
    rec = st.record(state, ex.id)
    rec["started"] = None
    rec.pop("mock_deadline", None)
    rec.pop("steps", None)
    st.save(state)
    return backup


def save_code(ex: Exercise, code: str, base_hash: str | None = None, force: bool = False) -> str:
    """Write the learner's code. Refuses (Conflict) if the file changed since base_hash was read."""
    path = ex.exercise_path
    if path.exists() and base_hash and not force and sha(path.read_text()) != base_hash:
        raise Conflict(f"{path.name} was changed outside the GUI since you opened it")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code)
    return sha(code)


def target_factor(ex: Exercise, rec: dict, state: dict) -> float:
    """How far the target of the next pass is stretched: only the first pass of a practice exercise, outside a
    mock round, for a learner whose level in Learn mode says the material is new."""
    if ex.is_lesson or rec.get("passes") or rec.get("mock_deadline"):
        return 1.0
    return st.first_pass_factor(state, ex.lang)


def first_pass_minutes(ex: Exercise, rec: dict, state: dict) -> int | None:
    """The longer target of a first pass, or None when the ordinary target applies."""
    factor = target_factor(ex, rec, state)
    return math.ceil(ex.minutes * factor) if factor > 1 else None


def record_pass(ex: Exercise) -> dict:
    """Log a pass (time, hints, peeks) and schedule the redo. A re-run of an already logged pass is ignored."""
    state = st.load()
    rec = st.record(state, ex.id)
    digest = st.file_hash(ex.exercise_path)
    if rec["passes"] and not rec.get("started") and rec["passes"][-1].get("hash") == digest:
        return {"already": True}
    seconds, late, deadline = None, False, rec.get("mock_deadline")
    factor = target_factor(ex, rec, state)
    if deadline:
        late = st.now() > datetime.fromisoformat(deadline)
    elif not ex.is_lesson:  # lesson exercises are untimed
        seconds = elapsed_seconds(rec)
    entry = {
        "date": st.now().isoformat(),
        "seconds": seconds,
        "hints": rec.get("hints_seen", 0),
        "solution_seen": rec.get("solution_seen", False),
        "late": late,
        "mock": bool(deadline),
        "hash": digest,
    }
    if factor > 1 and seconds is not None:
        entry["target_factor"] = factor
    rec["passes"].append(entry)
    rec.update(started=None, hints_seen=0, solution_seen=False)
    rec.pop("mock_deadline", None)
    st.save(state)
    return {"already": False, "entry": entry, "due": st.due_date(rec, ex.minutes)}


# ----------------------------------------------------------------------------- running pytest


def run_pytest(paths, target: str, extra=(), junit: Path | None = None, capture: bool = False, timeout=None, lang: str = PYTHON) -> ProcResult:
    env = dict(os.environ, GYM_TARGET=target, GYM_LANG=lang)
    cmd = [sys.executable, "-m", "pytest", *map(str, paths), *extra]
    if junit is not None:
        cmd += [f"--junitxml={junit}", "-o", "junit_family=xunit1"]
    return _run(cmd, env=env, capture=capture, timeout=timeout)


@dataclass
class Case:
    name: str
    outcome: str  # "pass" | "fail" | "skip"
    message: str = ""
    details: str = ""
    call: dict | None = None  # the call that made it fail and what came back (gymlib/failing.py)


def junit_cases(xml_path: Path) -> dict[str, list[Case]]:
    """exercise id -> test cases, from a pytest --junitxml report (xunit1)."""
    out: dict[str, list[Case]] = defaultdict(list)
    if not Path(xml_path).exists():
        return out
    for case in ET.parse(xml_path).getroot().iter("testcase"):
        where = (case.get("file") or "") + " " + (case.get("classname") or "") + " " + (case.get("name") or "")
        m = re.search(r"test_([a-z]+\d{2})_", where)
        if not m:
            continue
        failures = [c for c in case if c.tag in ("failure", "error")]
        skips = [c for c in case if c.tag == "skipped"]
        outcome = "skip" if skips else "fail" if failures else "pass"
        first = (skips or failures or [None])[0]
        message = (first.get("message") or "") if first is not None else ""
        details = (first.text or "") if first is not None else ""
        call = next((json.loads(p.get("value") or "null") for p in case.iter("property") if p.get("name") == "gym_call"), None)
        out[m.group(1)].append(Case(case.get("name") or "?", outcome, message, details, call if failures else None))
    return out


def junit_results(xml_path: Path) -> dict[str, list[tuple[str, str]]]:
    """exercise id -> [(test name, 'pass' | 'fail' | 'skip')]"""
    return {k: [(c.name, c.outcome) for c in v] for k, v in junit_cases(xml_path).items()}


@dataclass
class TestRun:
    returncode: int
    cases: list[Case]
    output: str
    timed_out: bool
    seconds: float
    compile_error: str = ""  # C++ and Rust: what the compiler said; no test ran

    @property
    def passed(self) -> int:
        return sum(c.outcome == "pass" for c in self.cases)

    @property
    def failed(self) -> int:
        return sum(c.outcome == "fail" for c in self.cases)

    @property
    def ok(self) -> bool:
        return self.returncode == 0 and self.passed > 0


def compile_answer(ex: Exercise, path: Path) -> str:
    """Compile an answer; returns the compiler's messages, or "" if all is well. For Python this finds syntax errors."""
    if ex.lang == PYTHON:
        try:
            compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
        except SyntaxError as exc:
            shown = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path.name
            line = (exc.text or "").rstrip("\n").expandtabs(1)
            arrow = f"\n    {line}\n    {' ' * ((exc.offset or 1) - 1)}^" if line.strip() else ""
            return f"{shown}:{exc.lineno}:{exc.offset or 1}: {type(exc).__name__}: {exc.msg}{arrow}"
        except (ValueError, OSError):  # a null byte, no file: pytest says what is wrong
            pass
        return ""
    from gymlib import bridge

    try:
        bridge.prepare(path, ex.relpath, ex.lang)
    except bridge.CompileError as exc:
        return str(exc)
    except ToolchainError as exc:
        raise ServiceError(str(exc)) from None
    return ""


def run_tests(ex: Exercise, target: str = "exercises", extra=None, capture: bool = True, timeout=TEST_TIMEOUT_S) -> TestRun:
    if not ex.test_path.exists():
        raise ServiceError(f"{ex.id} has no test file")
    extra = list(extra) if extra is not None else ["-q", "--tb=short", "--no-header"]
    t0 = time.monotonic()
    if message := compile_answer(ex, ROOT / target / ex.relpath):  # an absolute target replaces ROOT
        return TestRun(1, [], "", False, time.monotonic() - t0, compile_error=message)
    with tempfile.TemporaryDirectory() as tmp:
        junit = Path(tmp) / "result.xml"
        proc = run_pytest([ex.test_path], target, extra=[*extra, "-p", "gymlib.failing"], junit=junit, capture=capture, timeout=timeout, lang=ex.lang)
        cases = junit_cases(junit).get(ex.base_id, [])
    return TestRun(proc.returncode, cases, proc.stdout, proc.timed_out, time.monotonic() - t0)


# ----------------------------------------------------------------------------- build-it labs
# The exercise of a lab lists its steps (STEPS in the solution file) and names its tests test_step<N>_..., so
# that a test run can say which steps stand. The outcome of the last run is kept in the exercise's record.

_STEP_TEST = re.compile(r"^test_step0*(\d+)_")


def lab_steps(ex: Exercise, rec: dict | None = None) -> list[dict]:
    """[{"n", "title", "outcome": "pass" | "fail" | None}] for a lab's exercise; [] for any other exercise."""
    try:
        titles = ex.steps() if ex.is_lesson else []
    except (ValueError, SyntaxError):
        return []
    last = (rec or {}).get("steps", {})
    return [{"n": n, "title": title, "outcome": last.get(str(n))} for n, title in enumerate(titles, start=1)]


def record_steps(ex: Exercise, run: TestRun) -> list[dict]:
    """After a test run of a lab's exercise: remember which steps passed (a step passes when all its tests do)."""
    if not lab_steps(ex):
        return []
    outcome: dict[str, str] = {}
    for case in run.cases:
        m = _STEP_TEST.match(case.name)
        if m:
            outcome[m[1]] = "pass" if case.outcome == "pass" and outcome.get(m[1], "pass") == "pass" else "fail"
    state = st.load()
    rec = st.record(state, ex.id)
    rec["steps"] = outcome
    st.save(state)
    return lab_steps(ex, rec)


# ----------------------------------------------------------------------------- views for the GUI


def list_exercises() -> dict:
    """The practice exercises for the sidebar (lesson exercises are reached from their lessons)."""
    state = st.load()
    catalog = gym_catalog(st.lang(state))
    items = []
    for ex in catalog:
        rec = state["exercises"].get(ex.id, {})
        items.append(
            {
                "id": ex.id,
                "base_id": ex.base_id,
                "lang": ex.lang,
                "title": ex.title,
                "difficulty": ex.difficulty,
                "minutes": ex.minutes,
                "track": ex.track,
                "group": ex.group,
                "status": status(ex, state),
                "passes": len(rec.get("passes", [])),
            }
        )
    several = {e.track for e in catalog if len(e.languages()) > 1}  # tracks that also exist in C++ and Rust
    tracks = [{"id": t, "name": track_name(t), "languages": t in several} for t in dict.fromkeys(e.track for e in catalog)]
    return {"tracks": tracks, "exercises": items, "language": language_view(state)}


def exercise_detail(ex: Exercise) -> dict:
    stub_text(ex)
    state = st.load()
    if ensure_file(ex, state):
        st.save(state)
    code = ex.exercise_path.read_text()
    rec = state["exercises"].get(ex.id, {})
    hints = hints_of(ex)
    doc = ex.docstring()
    due = st.due_date(rec, ex.minutes) if rec.get("passes") and not ex.is_lesson else None
    from gymlib import learning, mine

    return {
        "id": ex.id,
        "base_id": ex.base_id,
        "lang": ex.lang,
        "languages": _versions(ex, state),
        "title": ex.title,
        "difficulty": ex.difficulty,
        "minutes": ex.minutes,
        "track": ex.track,
        "track_name": track_name(ex.track),
        "group": ex.group,
        "path": str(ex.exercise_path.relative_to(ROOT)),
        "statement": doc.split("\n", 1)[1].strip("\n") if "\n" in doc else "",
        "code": code,
        "hash": sha(code),
        "status": status(ex, state),
        "untouched": is_untouched(ex, code, state),
        "debugging": ex.track == "08_debugging",
        "elapsed": elapsed_seconds(rec),
        "mock_deadline": rec.get("mock_deadline"),
        "hints_total": len(hints),
        "hints": hints[: rec.get("hints_seen", 0)],
        "solution_seen": bool(rec.get("solution_seen")),
        "passes": len(rec.get("passes", [])),
        "due": due.isoformat() if due else None,
        "notes": load_notes(ex),
        "locked": is_locked(ex, state),
        "cheatsheet": cs.sheet_for_track(ex.track, ex.lang),
        "untimed": ex.is_lesson,
        "first_pass_minutes": first_pass_minutes(ex, rec, state),
        "lab_steps": lab_steps(ex, rec),  # a build-it lab: its steps and what the last test run said
        "mine": 0 if is_locked(ex, state) else mine.count(ex, state),  # answers in other languages, earlier attempts
        "lesson": learning.lesson_of_exercise(ex),  # the lesson this exercise belongs to (lesson exercises)
        "lessons": learning.lessons_for_exercise(ex, state),  # the lessons that prepare this gym exercise
    }


def _versions(ex: Exercise, state: dict) -> list[dict]:
    """The languages this exercise exists in, with how far you are in each."""
    found = [v for k in ex.languages() if (v := ex.in_lang(k))]
    return [{"key": v.lang, "name": LANGS[v.lang].name, "id": v.id, "status": status(v, state)} for v in found] if len(found) > 1 else []


# ----------------------------------------------------------------------------- learning aids (GUI phase 2)

NOTES_DIR = st.STATE_DIR / "notes"
STEPS = [
    ("clarify", "Clarify", "Restate the problem in your own words. Ask about input sizes, edge cases (empty, duplicates, negatives) and the exact output."),
    ("examples", "Examples", "Work one or two small examples by hand, including an edge case."),
    ("brute", "Brute force", "Describe the simplest correct approach and its time and space complexity."),
    ("optimise", "Optimise", "Which pattern fits? What repeated work can you remove? Name the target complexity."),
    ("code", "Code", "Write it while narrating what each part does and why."),
    ("test", "Test by hand", "Trace your code on an example and an edge case before running the tests."),
    ("complexity", "Complexity", "State the final time and space complexity, and one follow-up question you would expect."),
]
_STEP_HEADING = re.compile(r"^## \[( |x|X)\] (.+?)\s*$")


def notes_path(ex: Exercise) -> Path:
    return NOTES_DIR / f"{ex.id}.md"


def load_notes(ex: Exercise) -> list[dict]:
    """The interview-steps checklist with your notes, from .gym/notes/<id>.md."""
    done: dict[str, bool] = {}
    text: dict[str, list[str]] = {}
    path = notes_path(ex)
    if path.exists():
        current = None
        for line in path.read_text().split("\n"):
            m = _STEP_HEADING.match(line)
            if m:
                current = next((k for k, title, _ in STEPS if title == m.group(2)), None)
                if current:
                    done[current] = m.group(1).lower() == "x"
                    text[current] = []
            elif current:
                text[current].append(line)
    return [
        {"key": k, "title": title, "help": help_, "done": done.get(k, False), "text": "\n".join(text.get(k, [])).strip("\n")}
        for k, title, help_ in STEPS
    ]


def save_notes(ex: Exercise, steps: list) -> None:
    by_key = {s.get("key"): s for s in steps if isinstance(s, dict)}
    path = notes_path(ex)
    if not any(by_key.get(k, {}).get("done") or str(by_key.get(k, {}).get("text", "")).strip() for k, _, _ in STEPS):
        path.unlink(missing_ok=True)  # nothing left: no file
        return
    lines = [f"# {ex.id} · {ex.title}", "", "Interview-steps notes, written by the gym GUI (python gym.py gui).", ""]
    for k, title, _ in STEPS:
        step = by_key.get(k, {})
        body = str(step.get("text", "")).rstrip()
        lines += [f"## [{'x' if step.get('done') else ' '}] {title}", ""] + ([body, ""] if body else [])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")


def guides_for(ex: Exercise) -> list[dict]:
    """The pattern guide of the exercise's group (if any), then its track guide."""
    check_unlocked(ex, st.load(), "The pattern guide")
    out = []
    if ex.group:
        p = EXERCISES / ex.track / ex.group / "README.md"
        if p.exists():
            out.append({"title": "Pattern: " + ex.group.split("_", 1)[-1].replace("_", " "), "path": str(p.relative_to(ROOT)), "markdown": cs.with_versions(p)})
    p = EXERCISES / ex.track / "README.md"
    if p.exists():
        out.append({"title": "Track: " + track_name(ex.track), "path": str(p.relative_to(ROOT)), "markdown": p.read_text()})
    return out


def check_no_mock(what: str) -> None:
    """Reference material that is not tied to one exercise is locked for the whole round."""
    if active_mock(st.load()):
        raise ServiceError(LOCK_MESSAGE.format(what=what))


def cheatsheets() -> list[dict]:
    """The quick-reference sheets in cheatsheets/ (Python, algorithms, NumPy, PyTorch)."""
    check_no_mock("The cheat sheet")
    return [
        {"key": s.key, "title": s.title, "path": str(s.path.relative_to(ROOT)), "markdown": cs.with_versions(s.path), "sections": s.sections}
        for s in cs.load_sheets()
    ]


def cheatsheet_search(query: str, lang: str | None = None) -> list[dict]:
    """Per sheet: how many rows, items or snippets match every word of the query, and those parts as Markdown.
    Templates are searched and shown in one language: `lang`, or the one in use."""
    check_no_mock("The cheat sheet")
    lang = lang if lang in LANGS else st.lang(st.load())
    out = []
    for s in cs.load_sheets():
        found, count = cs.search(s.in_language(lang), query)
        out.append({"key": s.key, "title": s.title, "count": count, "markdown": cs.to_markdown(found)})
    return out


def solution_parts(ex: Exercise) -> dict:
    """For the compare view: records the peek like view_solution, returns clean reference code + Notes."""
    source = view_solution(ex)
    reference, notes = split_solution(source, ex.lang)
    return {"reference": reference, "notes": notes}


_TRY_RUNNER = r"""
import ast, contextlib, io, json, sys, traceback
from gymlib.loader import load_file

path, source, display, lang, rel, folder = sys.argv[1:]
buf = io.StringIO()
res = {"ok": True, "value": None, "error": ""}

def user_frames(exc):
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename in (path, "<try>")]
    head = "Traceback (your code):\n" + "".join(traceback.format_list(frames)) if frames else ""
    return head + "".join(traceback.format_exception_only(type(exc), exc))

with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    try:
        if lang == "python":
            module = load_file(path)
        else:
            from pathlib import Path

            from gymlib import bridge

            module = bridge.load(rel, lang, Path(folder))
        ns = dict(vars(module))
        if lang != "python":  # the call may be written as in the learner's language
            from gymlib.bridge import calls

            ns |= calls.HELPERS
            source = calls.to_python(source, lang)
        body = ast.parse(source, "<try>").body
        last = ast.Expression(body.pop().value) if body and isinstance(body[-1], ast.Expr) else None
        only = not body
        exec(compile(ast.Module(body, []), "<try>", "exec"), ns)
        value = eval(compile(last, "<try>", "eval"), ns) if last else None
        if last and (only or value is not None):
            text = repr(value)
            res["value"] = text if len(text) <= 5000 else text[:5000] + " …"
    except BaseException as exc:
        res["ok"] = False
        res["error"] = str(exc) if type(exc).__name__ == "CannotRead" else user_frames(exc).replace(path, display)
res["stdout"] = buf.getvalue()[-20000:]
sys.__stdout__.write("\x1eGYM-RESULT\x1e" + json.dumps(res) + "\n")
"""


def try_code(ex: Exercise, source: str, timeout=TRY_TIMEOUT_S) -> dict:
    """Run an expression or a few statements against your saved exercise file (like LeetCode's Run)."""
    if not source.strip():
        raise ServiceError("Type a call to try, for example the one from the Examples section.")
    if len(source) > 20000:
        raise ServiceError("That input is too long.")
    stub_text(ex)
    state = st.load()
    if ensure_file(ex, state):
        st.save(state)
    display = str(ex.exercise_path.relative_to(ROOT))
    if message := compile_answer(ex, ex.exercise_path):
        return {"ok": False, "timed_out": False, "compile_error": message, "stdout": "", "value": None, "error": ""}
    proc = _run([sys.executable, "-c", _TRY_RUNNER, str(ex.exercise_path), source, display, ex.lang, str(ex.relpath), str(EXERCISES)], timeout=timeout)
    if proc.timed_out:
        return {"ok": False, "timed_out": True, "timeout_s": timeout, "stdout": proc.stdout[-20000:], "value": None, "error": ""}
    marker = "\x1eGYM-RESULT\x1e"
    if marker in proc.stdout:
        before, _, after = proc.stdout.rpartition(marker)
        result = json.loads(after.strip().splitlines()[0])
        if before.strip():  # output written around the capture (e.g. by C extensions)
            result["stdout"] = before + result.get("stdout", "")
        result["timed_out"] = False
        return result
    return {"ok": False, "timed_out": False, "value": None, "stdout": "", "error": proc.stdout[-5000:] or "The run crashed without output."}


# ----------------------------------------------------------------------------- mock rounds (GUI phase 3; also used by the CLI)

MOCK_GRACE_S = 2 * 3600  # a round nobody finished stops locking 2 h after its deadline
LOCK_MESSAGE = "{what} is locked during the mock interview. Finish or abandon the round to use it."


def _dt(iso: str) -> datetime:
    return datetime.fromisoformat(iso)


def active_mock(state: dict) -> dict | None:
    """The running round, if it still locks (not finished, and not more than 2 h past its deadline)."""
    m = state.get("mock")
    if not m or st.now() > _dt(m["deadline"]) + timedelta(seconds=MOCK_GRACE_S):
        return None
    return m


def is_locked(ex: Exercise, state: dict) -> bool:
    m = active_mock(state)
    return bool(m) and ex.base_id in {i.split("@")[0] for i in m["ids"]}  # in any language: the idea is the same


def check_unlocked(ex: Exercise, state: dict, what: str) -> None:
    if is_locked(ex, state):
        raise ServiceError(LOCK_MESSAGE.format(what=what))


def mock_info(state: dict | None = None) -> dict | None:
    state = state if state is not None else st.load()
    m = state.get("mock")
    if not m:
        return None
    start, deadline, now = _dt(m["started"]), _dt(m["deadline"]), st.now()
    items = []
    for ex_id in m["ids"]:
        try:
            ex = find(ex_id)
        except KeyError:
            continue
        passes = state["exercises"].get(ex_id, {}).get("passes", [])
        p = next((p for p in reversed(passes) if p.get("mock") and _dt(p["date"]) >= start), None)
        items.append(
            {
                "id": ex_id, "title": ex.title, "minutes": ex.minutes, "difficulty": ex.difficulty,
                "passed": p is not None, "late": bool(p and p.get("late")),
                "seconds": int((_dt(p["date"]) - start).total_seconds()) if p else None,
            }
        )
    return {
        **m,
        "items": items,
        "remaining_s": max(0, int((deadline - now).total_seconds())),
        "over": now >= deadline,
        "locking": active_mock(state) is not None,
    }


def start_mock(track: str | None = None, difficulty: str = "medium", n: int = 2, minutes: int | None = None, lang: str | None = None) -> dict:
    """Pick n problems, reset them to fresh stubs (attempts backed up) and start one shared deadline. The problems
    are set in `lang` (default: the language in use) where they exist in it."""
    state = st.load()
    lang = lang or st.lang(state)
    if state.get("mock"):
        raise ServiceError("A mock round is already running. Finish or abandon it first.")
    n = max(1, min(int(n), 5))
    pool = [e for e in gym_catalog(lang) if matches_track(e, track) and difficulty in (None, "", "any", e.difficulty)]
    if any(e.lang != PYTHON for e in pool):
        _toolchain(lang)
    statuses = {e.id: status(e, state) for e in pool}
    pool = [e for e in pool if statuses[e.id] != "broken"]
    fresh = [e for e in pool if statuses[e.id] in ("new", "missing", "progress", "due")]
    source = fresh if len(fresh) >= n else pool
    if not source:
        raise ServiceError("No exercises match those filters.")
    picks = random.sample(source, min(n, len(source)))
    minutes = int(minutes) if minutes else sum(e.minutes for e in picks)
    start = st.now()
    deadline = start + timedelta(minutes=minutes)
    backups = {}
    for ex in picks:
        backup = backup_attempt(ex, state)
        write_stub(ex, state)
        st.record(state, ex.id).update(started=start.isoformat(), mock_deadline=deadline.isoformat())
        if backup:
            backups[ex.id] = str(backup.relative_to(ROOT))
    state["mock"] = {
        "ids": [e.id for e in picks], "started": start.isoformat(), "deadline": deadline.isoformat(),
        "minutes": minutes, "track": track or "any", "difficulty": difficulty or "any", "lang": lang,
    }
    st.save(state)
    return {"mock": mock_info(state), "backups": backups}


def end_mock(abandon: bool = False) -> dict:
    """Finish (or abandon) the round: unlock hints/solutions/guides and keep a summary."""
    state = st.load()
    info = mock_info(state)
    if not info:
        raise ServiceError("No mock round is running.")
    for ex_id in info["ids"]:
        rec = state["exercises"].get(ex_id)
        if rec and rec.get("mock_deadline") == info["deadline"]:
            rec.pop("mock_deadline", None)
            rec["started"] = None
    summary = {k: info[k] for k in ("started", "deadline", "minutes", "track", "difficulty", "items")}
    summary.update(ended=st.now().isoformat(), abandoned=bool(abandon))
    state["mocks"] = (state.get("mocks", []) + [summary])[-50:]
    state["mock"] = None
    st.save(state)
    return summary


# ----------------------------------------------------------------------------- today and progress (GUI phase 3)

ALGO_TRACKS = ("00_python_warmups", "01_algorithms")


def is_algo(ex: Exercise, lang: str) -> bool:
    """What a day's algorithm practice is made of: the warm-ups train Python itself, so they are for those who use it."""
    return ex.track in ALGO_TRACKS and (lang == PYTHON or ex.lang == lang)


DAILY = {"algo": 2, "ml": 1, "cards": 5}  # the daily session in PLAN.md


def due_reason(ex: Exercise, rec: dict) -> str:
    last = rec["passes"][-1]
    if last.get("solution_seen"):
        return "last time you peeked at the solution"
    if last.get("hints"):
        return f"last time you used {last['hints']} hint(s)"
    if last.get("late"):
        return "last time you finished after the mock deadline"
    if last.get("seconds") is not None and last["seconds"] > 1.5 * ex.minutes * 60 * last.get("target_factor", 1):
        return "last time it took more than 1.5x the target time"
    run = 0
    for p in reversed(rec["passes"]):
        if st.is_shaky(p, ex.minutes):
            break
        run += 1
    return f"spaced redo after {run} clean pass{'es' if run > 1 else ''}"


def today_plan() -> dict:
    from gymlib import learning, mine

    state = st.load()
    if learning.sync(state):
        st.save(state)
    lang = st.lang(state)
    catalog = gym_catalog(lang)
    now = st.now()
    today = now.date()
    redos, algo_done, ml_done = [], [], []
    elsewhere: dict[str, int] = defaultdict(int)  # redos that wait in another language
    for ex in [*catalog, *_other_versions(catalog)]:
        rec = state["exercises"].get(ex.id, {})
        passes = rec.get("passes", [])
        if not passes:
            continue
        item = {"id": ex.id, "title": ex.title, "minutes": ex.minutes, "difficulty": ex.difficulty}
        if len(passes) >= 2 and _dt(passes[-1]["date"]).date() == today:
            redos.append({**item, "done": True, "reason": "redone today"})
        else:
            due = st.due_date(rec, ex.minutes)
            if due and due <= now and ex.lang != lang and ex.in_lang(lang):
                elsewhere[ex.lang] += 1
            elif due and due <= now:
                redos.append({**item, "done": False, "reason": due_reason(ex, rec), "due": due.isoformat()})
        if _dt(passes[0]["date"]).date() == today:
            (algo_done if ex.track in ALGO_TRACKS else ml_done).append({**item, "done": True})

    def suggest(pred, k: int) -> list[dict]:
        out: list[dict] = []
        for wanted in (("progress",), ("new", "missing")):
            for ex in catalog:
                if len(out) >= k:
                    return out
                if pred(ex) and ex.id not in {o["id"] for o in out} and status(ex, state) in wanted:
                    out.append({"id": ex.id, "title": ex.title, "minutes": ex.minutes, "difficulty": ex.difficulty, "done": False})
        return out

    algo = algo_done + suggest(lambda e: is_algo(e, lang), max(0, DAILY["algo"] - len(algo_done)))
    ml = ml_done + suggest(lambda e: e.track not in ALGO_TRACKS, max(0, DAILY["ml"] - len(ml_done)))
    cards_today = sum(1 for r in state.get("quiz", {}).values() if r.get("last") and _dt(r["last"]).date() == today)
    redos.sort(key=lambda r: (r["done"], r.get("due", "")))
    return {
        "date": today.isoformat(),
        "redos": redos,
        "algo": algo,
        "ml": ml,
        "cards": {"done": cards_today, "target": DAILY["cards"]},
        "mock": mock_info(state),
        "learn": learning.today_block(state),
        "close": mine.passed_today(state),
        "other_redos": [{"lang": k, "name": LANGS[k].name, "n": n} for k, n in elsewhere.items()],
    }


def _other_versions(catalog) -> list[Exercise]:
    """The versions of these exercises in the languages that are not in use."""
    return [v for ex in catalog for k in LANGS if k != ex.lang and (v := ex.in_lang(k))]


def group_name(group: str) -> str:
    return group.split("_", 1)[-1].replace("_", " ")


def progress_summary() -> dict:
    from gymlib import learning, mine

    state = st.load()
    if learning.sync(state):
        st.save(state)
    catalog = gym_catalog(st.lang(state))
    now = st.now()
    tracks: dict[str, dict] = {}
    groups: dict[str, dict] = {}
    passes_all: list[tuple[Exercise, int, dict]] = []
    for ex in catalog:
        rec = state["exercises"].get(ex.id, {})
        passes = rec.get("passes", [])
        t = tracks.setdefault(ex.track, {"id": ex.track, "name": track_name(ex.track), "total": 0, "solved": 0, "due": 0})
        t["total"] += 1
        if passes:
            t["solved"] += 1
            if st.due_date(rec, ex.minutes) <= now:
                t["due"] += 1
        if ex.track == "01_algorithms" and ex.group:
            g = groups.setdefault(ex.group, {"id": ex.group, "name": group_name(ex.group), "total": 0, "solved": 0})
            g["total"] += 1
            g["solved"] += bool(passes)
        passes_all += [(ex, k, p) for k, p in enumerate(passes)]
    # Activity, speed and practice time count in every language; the totals above are those of the language in use.
    for ex in _other_versions(catalog):
        passes_all += [(ex, k, p) for k, p in enumerate(state["exercises"].get(ex.id, {}).get("passes", []))]
    # Lesson exercises count as activity (streak, last 4 weeks) but not towards solved totals or speed.
    lesson_dates = [
        _dt(p["date"])
        for ex in load_catalog()[0]
        if ex.is_lesson
        for p in st.passes_in_any_language(state, ex.id)
    ]
    days = {_dt(p["date"]).date() for _, _, p in passes_all} | {d.date() for d in lesson_dates}
    streak, day = 0, now.date()
    if day not in days:
        day -= timedelta(days=1)
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    activity = []
    for i in range(27, -1, -1):
        d = now.date() - timedelta(days=i)
        n = sum(1 for _, _, p in passes_all if _dt(p["date"]).date() == d) + sum(1 for x in lesson_dates if x.date() == d)
        activity.append({"date": d.isoformat(), "passes": n})
    speed = []
    for k, label in enumerate(["1st pass", "2nd pass", "3rd pass", "4th+"]):
        ratios = [
            p["seconds"] / (ex.minutes * 60)
            for ex, idx, p in passes_all
            if p.get("seconds") is not None and (idx == k or (k == 3 and idx >= 3))
        ]
        speed.append({"label": label, "n": len(ratios), "ratio": round(sum(ratios) / len(ratios), 2) if ratios else None})
    by_language = mine.patterns(state)
    return {
        "language": language_view(state),
        "by_language": by_language,
        "weakest": mine.weakest(by_language),
        "languages": [{"key": k, "name": LANGS[k].name} for k in mine.used_languages(state)],
        "solved": sum(t["solved"] for t in tracks.values()),
        "total": len(catalog),
        "due": sum(t["due"] for t in tracks.values()),
        "streak": streak,
        "week": sum(1 for _, _, p in passes_all if _dt(p["date"]) >= now - timedelta(days=7)),
        "practice_seconds": sum(p.get("seconds") or 0 for _, _, p in passes_all),
        "passes": len(passes_all),
        "tracks": list(tracks.values()),
        "patterns": list(groups.values()),
        "activity": activity,
        "speed": speed,
        "mocks": state.get("mocks", [])[-10:][::-1],
        "quiz": quiz_banks(state),
        "lessons": learning.counts(state),
        "modules": learning.counts_by_module(state),
    }


# ----------------------------------------------------------------------------- flashcards (shared by gym.py quiz and the GUI)


def _card_dict(c, qstate: dict) -> dict:
    return {"key": c.key, "file": c.file, "n": c.n, "text": c.text, "tag": c.tag, "body": c.body, "answer": c.answer, "record": qstate.get(c.key)}


def quiz_banks(state: dict | None = None) -> list[dict]:
    from gymlib.mine import used_languages
    from gymlib.quiz import THEORY, bank_lang, parse_file

    state = state if state is not None else st.load()
    q = state.get("quiz", {})
    banks = []
    for path in sorted(THEORY.glob("[0-9]*.md")):
        if bank_lang(path.stem) and bank_lang(path.stem) not in used_languages(state):
            continue
        cards = parse_file(path)
        first = path.read_text().split("\n", 1)[0]
        seen = [q[c.key] for c in cards if c.key in q]
        banks.append(
            {
                "file": path.stem, "title": first.lstrip("# ").strip() or path.stem, "count": len(cards),
                "core": sum(c.tag == "core" for c in cards), "seen": len(seen), "right": sum(bool(r.get("last_ok")) for r in seen),
            }
        )
    return banks


def quiz_pick(topic: str | None = None, core: bool = False, n: int = 1, exclude=()) -> list:
    """Cards in study order: missed last time (oldest first), then never seen (random), then least recently seen."""
    from gymlib.mine import used_languages
    from gymlib.quiz import load_cards

    state = st.load()
    q = state.get("quiz", {})
    skip = set(exclude)
    cards = [c for c in load_cards(topic, langs=used_languages(state)) if (not core or c.tag == "core") and c.key not in skip]

    def priority(c):
        r = q.get(c.key)
        if r is not None and not r.get("last_ok"):
            return (0, r.get("last", ""))
        if r is None:
            return (1, random.random())
        return (2, r.get("last", ""))

    return sorted(cards, key=priority)[:n]


def quiz_next(topic: str | None = None, core: bool = False, exclude=()) -> dict | None:
    picked = quiz_pick(topic, core, 1, exclude)
    return _card_dict(picked[0], st.load().get("quiz", {})) if picked else None


def quiz_answer(key: str, ok: bool) -> None:
    state = st.load()
    r = state.setdefault("quiz", {}).setdefault(key, {"seen": 0, "right": 0})
    r.update(seen=r["seen"] + 1, right=r["right"] + bool(ok), last=st.now().isoformat(), last_ok=bool(ok))
    st.save(state)


def quiz_bank(file: str) -> list[dict]:
    from gymlib.quiz import THEORY, parse_file

    path = THEORY / f"{file}.md"
    if not re.fullmatch(r"[0-9]{2}_[a-z0-9_]+", file) or not path.exists():
        raise ServiceError(f"No question bank {file!r}")
    q = st.load().get("quiz", {})
    return [_card_dict(c, q) for c in parse_file(path)]
