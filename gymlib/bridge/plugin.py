"""pytest hooks for compiled answers (imported by tests/conftest.py when GYM_LANG names a compiled language).

- A clock that leaves the bridge out: tests limit the time of the learner's code, not of passing data to it.
- The speed check: a compiled brute force is fast enough to beat limits made for Python, so a test that takes
  noticeable time is repeated with the reference solution in the same language, and the two are compared.
- `@pytest.mark.not_for("cpp", "rust", reason="...")` leaves out tests that make no sense in those languages.
"""

from __future__ import annotations

import random
import time
from pathlib import Path

import pytest

from gymlib import bridge, langs
from gymlib.loader import ROOT, relpath_for_test, target_dir

SLOW_FROM_S = 0.05  # below this, the difference may come from the containers and not from the algorithm
SLOW_FACTOR = 15.0

_perf_counter, _monotonic = time.perf_counter, time.monotonic
time.perf_counter = lambda: _perf_counter() - bridge.Costs.bridge
time.monotonic = lambda: _monotonic() - bridge.Costs.bridge


def pytest_collection_modifyitems(config, items) -> None:
    out = [x for x in items if (mark := x.get_closest_marker("not_for")) and langs.current() in mark.args]
    if out:
        config.hook.pytest_deselected(items=out)
        items[:] = [x for x in items if x not in out]


class TooSlow(AssertionError):
    pass


_references: dict[Path, object] = {}


def _reference(item):
    """The reference solution in the same language, compiled the first time it is needed."""
    rel = relpath_for_test(item.path)
    if rel not in _references:
        _references[rel] = bridge.load(rel, langs.current(), ROOT / "solutions")
    return _references[rel]


def _cost_of(item, module) -> float:
    """Seconds the answer in `module` spends in this test."""
    own, item.module.m = item.module.m, module
    try:
        module._gym_answer.between_tests()
        random.seed(0)
        before = bridge.Costs.answer
        item.runtest()
        return bridge.Costs.answer - before
    finally:
        item.module.m = own


def _duration(seconds: float) -> str:
    return f"{seconds:.1f} s" if seconds >= 1 else f"{seconds * 1000:.1f} ms"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    module = getattr(item.module, "m", None)
    answer = getattr(module, "_gym_answer", None)
    if answer is None:
        yield
        return
    answer.between_tests()
    before = bridge.Costs.answer
    outcome = yield
    spent = bridge.Costs.answer - before
    if outcome.excinfo is not None or spent < SLOW_FROM_S or target_dir() == ROOT / "solutions":
        return
    try:
        reference = _cost_of(item, _reference(item))
    except Exception:  # no reference to compare with
        return
    if spent > SLOW_FACTOR * reference:
        try:
            spent = min(spent, _cost_of(item, module))  # once more: the computer may have been busy
        except AssertionError:  # the second time it was too slow for the test's own limit: the first time counts
            pass
    if spent >= SLOW_FROM_S and spent > SLOW_FACTOR * reference:
        outcome.force_exception(TooSlow(
            f"right answers, but too slow: your code needs {_duration(spent)} for this test, the reference solution "
            f"{_duration(reference)} ({spent / max(reference, 1e-6):.0f} times less). "
            "Look at 'Aim for' in the problem: a better algorithm is needed, not faster code."
        ))
