"""The parts of gymlib/mine.py that need no server: patterns by language, takeaways, and what is left out of an answer."""

import sys
from datetime import timedelta
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gymlib import mine  # noqa: E402
from gymlib import state as st  # noqa: E402
from gymlib.catalog import find  # noqa: E402
from gymlib.service import ServiceError  # noqa: E402


def passed(seconds=60, days=1, **kw):
    return {"passes": [{"date": (st.now() - timedelta(days=days)).isoformat(), "seconds": seconds, "hash": "x", **kw}]}


def state(**records):
    return {"exercises": {k.replace("_", "@"): v for k, v in records.items()}}


def test_patterns_by_language():
    s = state(alg01=passed(hints=2), alg02=passed(), alg01_cpp=passed(solution_seen=True), alg19=passed())
    rows = {r["name"]: r for r in mine.patterns(s)}
    first = rows["arrays hashing"]
    assert list(first["langs"]) == ["python", "cpp"], "only the languages that were used"
    assert {k: first["langs"]["python"][k] for k in ("solved", "clean", "hints", "peeks")} == {"solved": 2, "clean": 1, "hints": 2, "peeks": 0}
    assert {k: first["langs"]["cpp"][k] for k in ("solved", "clean", "hints", "peeks")} == {"solved": 1, "clean": 0, "hints": 0, "peeks": 1}
    assert first["lesson"]["id"] == "hash1", "the lesson of a problem that was not clean"
    assert [r["name"] for r in mine.weakest(list(rows.values()))] == ["arrays hashing"], "the stack problem was clean"
    assert rows["trees"]["unsure"] is None and rows["stack"]["unsure"] == 0


def test_the_time_is_measured_against_the_target_of_that_pass():
    target = find("alg01", "python").minutes * 60
    s = state(alg01=passed(seconds=2 * target, target_factor=2.0))
    (row,) = [r for r in mine.patterns(s) if r["name"] == "arrays hashing"]
    assert row["langs"]["python"]["ratio"] == 1.0 and row["langs"]["python"]["clean"] == 1


def test_an_answer_is_shown_without_the_statement():
    for ex_id, lang, start in (("alg08", "python", "from __future__"), ("alg08", "cpp", '#include "gym.hpp"'), ("alg08", "rust", "// >>> HIDE")):
        text = find(ex_id, lang).solution_source()
        own = mine._own(text)
        assert own.startswith(start) and text.endswith(own), (ex_id, lang)
    assert mine._own("def f():\n    return 1\n") == "def f():\n    return 1\n"
    assert mine._own('"""my own words"""\nx = 1\n') == '"""my own words"""\nx = 1\n', "only the gym's statement goes"


def test_takeaways_are_kept_for_the_problem(monkeypatch, tmp_path):
    monkeypatch.setattr(st, "STATE_DIR", tmp_path)
    monkeypatch.setattr(st, "STATE_FILE", tmp_path / "state.json")
    assert mine.set_takeaway(find("alg01", "cpp"), "  what I need,\nminus what I saw ")["text"] == "what I need, minus what I saw"
    assert mine.takeaway(find("alg01", "rust"), st.load())["text"] == "what I need, minus what I saw", "one for all languages"
    with pytest.raises(ServiceError, match="at most"):
        mine.set_takeaway(find("alg01", "python"), "x" * (mine.MAX_TAKEAWAY + 1))
    assert mine.set_takeaway(find("alg01", "python"), "") is None and st.load()["takeaways"] == {}


def test_a_problem_passed_today_is_listed_once():
    s = state(alg01=passed(days=0), alg01_rust=passed(days=0), alg02=passed(days=1), np01=passed(days=0))
    s["takeaways"] = {"alg01": {"text": "a map of what I saw", "date": st.now().isoformat()}}
    rows = mine.passed_today(s)
    assert [(r["id"].split("@")[0], r["takeaway"]) for r in rows] == [("alg01", "a map of what I saw"), ("np01", "")]
