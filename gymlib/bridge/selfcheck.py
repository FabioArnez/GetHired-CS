"""For maintainers: `gym.py selfcheck --lang cpp|rust [TRACK ...]`.

Every C++ or Rust solution must compile and pass its tests, every fresh stub must compile and fail all of them, and
every deliberately slow answer in tests/slow/ must be refused by at least one test.
"""

from __future__ import annotations

import os
import re
import shutil
import tempfile
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from gymlib import langs
from gymlib import service as svc
from gymlib.bridge import build as builds
from gymlib.catalog import TESTS, Exercise, matches_track, variants
from gymlib.stubs import StubError

SLOW = TESTS / "slow"  # tests/slow/<track>/[<group>/]alg01_two_sum.cpp: right answers with a poor complexity
SLOW_WORDS = re.compile(r"too slow|within|\btook\b|elapsed|\b\d[\d.]* ?(?:m?s|seconds)\b")  # how tests say "too slow"
WORKERS = int(os.environ.get("GYM_JOBS") or max(2, (os.cpu_count() or 4) // 2))  # programs compiled or run at a time


def _compile(jobs: Iterable[tuple[Exercise, Path]]) -> dict[Path, str]:
    """Compile many answers at a time; path -> what the compiler said ("" if nothing)."""
    jobs = list(jobs)
    if jobs:
        svc.compile_answer(*jobs[0])  # builds the shared part once, before the others start
    with ThreadPoolExecutor(WORKERS) as pool:
        return dict(zip([p for _, p in jobs], pool.map(lambda j: svc.compile_answer(*j), jobs)))


def _outcomes(runs: dict[str, list[Exercise]], lang: str, tmp: Path) -> dict[str, dict[str, list[svc.Case]]]:
    """Run tests against several targets, in WORKERS processes. target -> exercise id -> cases."""
    jobs = [(target, exs[i::WORKERS]) for target, exs in runs.items() for i in range(WORKERS) if exs[i::WORKERS]]

    def run(k: int) -> dict[str, list[svc.Case]]:
        junit = tmp / f"{k}.xml"
        extra = ["-q", "--tb=short", "--no-header", "--continue-on-collection-errors"]
        svc.run_pytest([e.test_path for e in jobs[k][1]], jobs[k][0], extra, junit=junit, capture=True, lang=lang)
        return svc.junit_cases(junit)

    out: dict[str, dict[str, list[svc.Case]]] = {target: {} for target in runs}
    with ThreadPoolExecutor(WORKERS) as pool:
        for (target, _), found in zip(jobs, pool.map(run, range(len(jobs)))):
            out[target].update(found)
    return out


def check(lang: str, filters: list[str], say: Callable[[str], None] = lambda text: None) -> tuple[int, list[str]]:
    """(number of exercises checked, problems)"""
    exs, problems = variants(lang)
    exs = [e for e in exs if not filters or any(matches_track(e, f) for f in filters)]
    if filters:
        problems = [p for p in problems if any(f in p for f in filters)]
    if not exs:
        return 0, [*problems, f"no {langs.LANGS[lang].name} solution matches {' '.join(filters)}"]
    tmp = Path(tempfile.mkdtemp(prefix="gym-selfcheck-"))
    try:
        stubs = tmp / "stubs"
        for ex in list(exs):
            try:
                text = ex.stub()
            except (StubError, ValueError) as exc:
                problems.append(f"{ex.id}: {exc}")
                exs.remove(ex)
                continue
            (stubs / ex.relpath).parent.mkdir(parents=True, exist_ok=True)
            (stubs / ex.relpath).write_text(text)
        slow = [e for e in exs if (SLOW / e.relpath).exists()]
        say(f"Compiling {len(exs)} solutions, their stubs and {len(slow)} slow answers ...")
        errors = _compile([(e, p) for e in exs for p in (e.solution_path, stubs / e.relpath)] + [(e, SLOW / e.relpath) for e in slow])
        for ex in exs:
            for path, what in ((ex.solution_path, "solution"), (stubs / ex.relpath, "fresh stub"), (SLOW / ex.relpath, "slow answer")):
                if errors.get(path):
                    problems.append(f"{ex.id}: the {what} does not compile:\n{errors[path]}")
        good = [e for e in exs if not errors[e.solution_path] and not errors[stubs / e.relpath]]

        say(f"Running {len(good)} test files against the solutions, the stubs and the slow answers ...")
        beatable = [e for e in slow if e in good and not errors[SLOW / e.relpath]]
        solved, empty, beaten = _outcomes({"solutions": good, str(stubs): good, str(SLOW): beatable}, lang, tmp).values()
        for ex in good:
            cases = solved.get(ex.base_id, [])
            if not cases:
                problems.append(f"{ex.id}: no tests ran")
            for c in cases:
                if c.outcome != "pass":
                    problems.append(f"{ex.id}: the solution fails {c.name}: {_last_line(c)}")
            passing = [c.name for c in empty.get(ex.base_id, []) if c.outcome == "pass"]
            if passing or not empty.get(ex.base_id):
                problems.append(f"{ex.id}: test(s) pass on the empty stub: {', '.join(passing[:4]) or 'none ran'}")
        for ex in slow:
            cases = beaten.get(ex.base_id, [])
            if ex in beatable and not cases:
                problems.append(f"{ex.id}: no tests ran against the slow answer")
            if cases and all(c.outcome == "pass" for c in cases):
                problems.append(f"{ex.id}: the slow answer in {SLOW.relative_to(TESTS.parent)}/ passes every test")
            for c in cases:
                if c.outcome != "pass" and not SLOW_WORDS.search(c.message + c.details):
                    problems.append(f"{ex.id}: the slow answer is wrong, not slow, in {c.name}: {_last_line(c)}")
    finally:
        builds.forget(tmp)
        shutil.rmtree(tmp, ignore_errors=True)
    return len(exs), problems


def _last_line(c: svc.Case) -> str:
    text = (c.message or c.details).strip().splitlines()
    return text[0][:300] if text else "?"


def run(lang: str, filters: list[str], paint: Callable) -> int:
    name = langs.LANGS[lang].name
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        print(paint(str(exc), "31"))
        return 1
    n, problems = check(lang, filters, lambda text: print(paint(text, "1"), flush=True))
    print()
    for p in problems:
        print(paint("  FAIL  ", "31") + p)
    print(paint(f"\nselfcheck: {n} exercises in {name}, {len(problems)} problem(s).", "1"))
    return 1 if problems else 0
