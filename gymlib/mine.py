"""What the learner has made: answers in every language and earlier attempts, takeaways, and how sure each pattern is."""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from gymlib import service as svc
from gymlib import state as st
from gymlib.catalog import Exercise, gym_catalog
from gymlib.langs import LANGS, PYTHON

MAX_TAKEAWAY = 300
_HEADER = re.compile(r'\A(?:"""[a-z]+\d+ · .*?"""|(?://[^\n]*(?:\n|\Z))+)\n*', re.S)  # the statement, or the first comment
_STAMP = re.compile(r"(\d{8}-\d{6})")


# ----------------------------------------------------------------------------- my code


def _passes_of(ex: Exercise, state: dict) -> list[dict]:
    return state["exercises"].get(ex.id, {}).get("passes", [])


def _reviewing(ex: Exercise, state: dict) -> bool:
    """The file in the editor is the passed one, so there is nothing left to spoil."""
    rec = state["exercises"].get(ex.id, {})
    return bool(rec.get("passes")) and not rec.get("started") and ex.exercise_path.exists() and rec["passes"][-1].get("hash") == st.file_hash(ex.exercise_path)


def _entries(ex: Exercise, state: dict) -> list[tuple[dict, Path]]:
    """Every answer of the learner to this problem: the files of the other languages, then attempts, newest first."""
    out = []
    for k in ex.languages():
        v = ex.in_lang(k)
        if v is None:
            continue
        passes = _passes_of(v, state)
        passed = {p.get("hash"): p["date"] for p in passes}
        solved_from = passes[0]["date"] if passes else None
        redo = bool(passes) and not _reviewing(v, state)  # it is being written again, or a fresh stub waits for that
        files: list[tuple[str, Path, str | None]] = []
        now = None
        if v.exercise_path.exists() and not svc.is_untouched(v, v.exercise_path.read_text(), state):
            now = st.file_hash(v.exercise_path)
            if v.id != ex.id:  # its own file is in the editor
                files.append(("now", v.exercise_path, None))
        folder = st.ATTEMPTS_DIR / v.id
        for path in sorted(folder.glob(f"*{LANGS[v.lang].ext}"), reverse=True) if folder.is_dir() else ():
            m = _STAMP.match(path.name)
            files.append(("attempt", path, datetime.strptime(m[1], "%Y%m%d-%H%M%S").isoformat() if m else None))
        met = {now} if now else set()
        for kind, path, date in files:
            digest = st.file_hash(path)
            if kind == "attempt" and digest in met:
                continue  # the same text again
            met.add(digest)
            entry = {
                "key": f"{v.id}/{'now' if kind == 'now' else path.name}", "lang": v.lang, "name": LANGS[v.lang].name, "kind": kind,
                "passed": digest in passed, "date": passed.get(digest) or date,
                # Written by somebody who had solved it already, and that language has a redo to do: a look at the solution of
                # that redo, wherever it is opened. (An answer that was edited before the reset has another hash than its pass.)
                "peek": kind == "attempt" and redo and (digest in passed or not date or date >= solved_from),
            }  # fmt: skip
            out.append((entry, path))
    out.sort(key=lambda x: (x[0]["lang"] == ex.lang, x[0]["kind"] != "now", not x[0]["passed"]))
    return out


def _own(text: str) -> str:
    """The answer without the statement above it: the page shows that in another tab."""
    return _HEADER.sub("", text, count=1)


def count(ex: Exercise, state: dict) -> int:
    return len(_entries(ex, state))


def my_code(ex: Exercise) -> list[dict]:
    """The entries with their code; the code of an entry that would be a peek is held back until it is asked for."""
    state = st.load()
    svc.check_unlocked(ex, state, "Your earlier code")
    return [{**e, "code": None if e["peek"] else _own(path.read_text())} for e, path in _entries(ex, state)]


def show_code(ex: Exercise, key: str) -> str:
    """One entry on request. Notes the peek if it is one."""
    state = st.load()
    svc.check_unlocked(ex, state, "Your earlier code")
    for entry, path in _entries(ex, state):
        if entry["key"] == key:
            if entry["peek"]:
                st.record(state, entry["key"].split("/")[0])["solution_seen"] = True
                st.save(state)
            return _own(path.read_text())
    raise svc.ServiceError("There is no such attempt any more.")


# ----------------------------------------------------------------------------- takeaways


def takeaway(ex: Exercise, state: dict) -> dict | None:
    """The learner's own line about the trick: one for each problem, whatever the language."""
    if svc.is_locked(ex, state):
        return None  # it is the best hint there is
    return state.get("takeaways", {}).get(ex.base_id)


def set_takeaway(ex: Exercise, text: str) -> dict | None:
    if ex.is_lesson:
        raise svc.ServiceError("Takeaways belong to the exercises of the gym, not to those of a lesson.")
    text = " ".join(text.split())
    svc.check_unlocked(ex, st.load(), "Your takeaway")
    if len(text) > MAX_TAKEAWAY:
        raise svc.ServiceError(f"One line, please: at most {MAX_TAKEAWAY} characters (this has {len(text)}).")
    state = st.load()
    if text:
        state.setdefault("takeaways", {})[ex.base_id] = {"text": text, "date": st.now().isoformat()}
    else:
        state.get("takeaways", {}).pop(ex.base_id, None)
    st.save(state)
    return takeaway(ex, state)


def passed_today(state: dict) -> list[dict]:
    """The problems passed today, one row for each, with their takeaways ("5 · Close" on Today)."""
    today, out = st.now().date(), {}
    for ex in gym_catalog(PYTHON):
        for k in ex.languages():
            v = ex.in_lang(k)
            if v and any(datetime.fromisoformat(p["date"]).date() == today for p in _passes_of(v, state)):
                out[ex.base_id] = {"id": v.id, "title": ex.title, "takeaway": (takeaway(ex, state) or {}).get("text", "")}
    return list(out.values())


# ----------------------------------------------------------------------------- patterns by language


def used_languages(state: dict) -> list[str]:
    """The languages with at least one pass, and the one in use, in the usual order."""
    used = {ex_id.partition("@")[2] or PYTHON for ex_id, rec in state["exercises"].items() if rec.get("passes")}
    return [k for k in LANGS if k in used or k == st.lang(state)]


def patterns(state: dict) -> list[dict]:
    """For each pattern of the algorithms track and each language in use: how many problems are solved, how many of them
    cleanly the last time, and the help and the time that they took."""
    from gymlib import learning

    groups: dict[str, list[Exercise]] = defaultdict(list)
    for ex in gym_catalog(PYTHON):
        if ex.track == "01_algorithms" and ex.group:
            groups[ex.group].append(ex)
    rows = []
    for group, exercises in groups.items():
        by_lang, unsure = {}, []
        for k in used_languages(state):
            cell = {"solved": 0, "clean": 0, "hints": 0, "peeks": 0, "ratio": None}
            ratios = []
            for ex in exercises:
                v = ex.in_lang(k)
                passes = _passes_of(v, state) if v else []
                if not passes:
                    continue
                last = passes[-1]
                shaky = st.is_shaky(last, ex.minutes)
                cell["solved"] += 1
                cell["clean"] += not shaky
                cell["hints"] += last.get("hints", 0)
                cell["peeks"] += bool(last.get("solution_seen"))
                if shaky:
                    unsure.append(ex)
                if last.get("seconds") is not None:
                    ratios.append(last["seconds"] / (ex.minutes * 60 * last.get("target_factor", 1)))
            cell["ratio"] = round(sum(ratios) / len(ratios), 2) if ratios else None
            by_lang[k] = cell
        solved = sum(c["solved"] for c in by_lang.values())
        # the idea is the same in every language, so the lesson is the one for the Python exercise
        lessons = [x for ex in [*unsure, *exercises] for x in learning.lessons_for_exercise(ex, state)]
        rows.append(
            {
                "id": group, "name": svc.group_name(group), "total": len(exercises), "langs": by_lang,
                "unsure": round(1 - sum(c["clean"] for c in by_lang.values()) / solved, 2) if solved else None,
                "lesson": {k: lessons[0][k] for k in ("id", "title")} if lessons else None,
            }  # fmt: skip
        )
    return rows


def weakest(rows: list[dict], n: int = 3) -> list[dict]:
    """The patterns that needed help or time most often, the worst first."""
    unsure = [r for r in rows if r["unsure"]]
    return sorted(unsure, key=lambda r: -r["unsure"])[:n]
