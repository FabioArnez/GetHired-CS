"""Your progress: start times, hints used, passes, and the spaced-repetition schedule.

Stored in .gym/state.json (git-ignored by default).
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

from gymlib.loader import ROOT

STATE_DIR = ROOT / ".gym"
STATE_FILE = STATE_DIR / "state.json"
ATTEMPTS_DIR = STATE_DIR / "attempts"

# Days until the next redo after the 1st, 2nd, 3rd, 4th+ clean pass.
REVIEW_DAYS = [3, 7, 21, 60]
# A pass that needed hints, the solution, or much more than the target time comes back soon.
SHAKY_REVIEW_DAYS = 2
# The first pass of an exercise is where the idea is learned, so its target is longer for learners who said that
# the material is new to them (their level in Learn mode). Redos always use the target printed on the exercise.
FIRST_PASS_FACTOR = {"new": 2.0, "standard": 1.5}


def now() -> datetime:
    return datetime.now().replace(microsecond=0)


def load() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"version": 1, "exercises": {}}


def save(state: dict) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True))
    tmp.replace(STATE_FILE)


def record(state: dict, ex_id: str) -> dict:
    return state["exercises"].setdefault(
        ex_id, {"passes": [], "started": None, "hints_seen": 0, "solution_seen": False}
    )


def lang(state: dict) -> str:
    """The language the learner works in now. Exercises that exist only in Python stay in Python."""
    from gymlib.langs import LANGS, PYTHON

    return state.get("lang") if state.get("lang") in LANGS else PYTHON


def passes_in_any_language(state: dict, base_id: str) -> list[dict]:
    """The passes of an exercise in all languages, oldest first."""
    recs = state.get("exercises", {})
    found = [p for k, r in recs.items() if k.split("@", 1)[0] == base_id for p in r.get("passes", [])]
    return sorted(found, key=lambda p: p["date"])


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def knows(state: dict, language: str) -> str | None:
    """What the learner said about a language: "new" to it, "used" to it, or None when they were not asked."""
    return state.get("learn", {}).get("knows", {}).get(language)


def first_pass_factor(state: dict, language: str | None = None) -> float:
    """By the learner's level; somebody who is new to the language gets at least the longer target of "standard"."""
    factor = FIRST_PASS_FACTOR.get(state.get("learn", {}).get("level"), 1.0)
    return max(factor, FIRST_PASS_FACTOR["standard"]) if language and knows(state, language) == "new" else factor


def is_shaky(p: dict, target_minutes: int) -> bool:
    """`target_factor` is stored with a first pass that was made under a longer target."""
    slow = p.get("seconds") is not None and p["seconds"] > 1.5 * target_minutes * 60 * p.get("target_factor", 1)
    return bool(p.get("hints") or p.get("solution_seen") or p.get("late") or slow)


def due_date(rec: dict, target_minutes: int) -> datetime | None:
    passes = rec.get("passes", [])
    if not passes:
        return None
    run = 0  # consecutive clean passes at the end: a lapse restarts the ladder
    for p in reversed(passes):
        if is_shaky(p, target_minutes):
            break
        run += 1
    days = REVIEW_DAYS[min(run, len(REVIEW_DAYS)) - 1] if run else SHAKY_REVIEW_DAYS
    return datetime.fromisoformat(passes[-1]["date"]) + timedelta(days=days)


def fmt_duration(seconds: float | None) -> str:
    if seconds is None:
        return "—"
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
