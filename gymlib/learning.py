"""Learn mode: progress through the lessons, grading of their questions, and spaced lesson reviews.

Progress lives in .gym/state.json under "learn":

    {"level": "new" | "standard" | "refresh" | null,
     "lessons": {"<lesson id>": {
         "answers": {"<block key>": {"tries": 2, "ok": true, "first_ok": false, "last": "<iso>"}},
         "studied": "<iso>",            # the full lesson was opened (so it cannot be "tested out" any more)
         "done": "<iso>", "tested_out": false, "skipped": false,
         "placed": true,                # skipped because the placement plan said so (a new plan may undo it)
         "reviews": [{"date": "<iso>", "right": 3, "total": 3}]}},
     "plan": {"<module id>": "check" | "skip"},      # how the lessons of a module open, from the placement check
     "placement": {"date": "<iso>", "results": {"<module id>": {"right": 2, "answered": 3, "total": 3}},
                   "applied": "<iso>"},
     "patterns": {"<item key>": {"seen": 2, "right": 1, "last": "<iso>", "last_ok": true}}}

A lesson is done when every question (predict, quiz, explain) and by-hand exercise is resolved and every 'write'
exercise (in a lab: the 'build' exercise) has a pass. The other steps (arrange, 'complete' exercises, traces) are
scaffolding: offered, never required. A by-hand exercise is stored like an answer: "tries" counts finished runs
and "first_ok" says that the first run had no wrong move.
"""

from __future__ import annotations

import contextlib
import random
import re
from collections import Counter
from datetime import datetime, timedelta
from itertools import zip_longest

from gymlib import lessons as ls
from gymlib import service as svc
from gymlib import state as st
from gymlib import tracer
from gymlib.catalog import Exercise, find
from gymlib.langs import LANGS, ToolchainError, compiler
from gymlib.runner import run_snippet

# Two questions place a learner: how well they know algorithms (the level), and how well they know the language they
# work in now (state["learn"]["knows"][lang], asked for each language they use).
LEVEL_INFO = {
    "new": (
        "New to programming",
        "Every lesson shows all of its steps, and times and targets are longer.",
    ),
    "standard": (
        "I can program, but data structures and algorithms are new to me",
        "Each lesson explains first, then asks you to predict, complete and write.",
    ),
    "refresh": (
        "I have studied data structures and algorithms before",
        "Each lesson opens with its questions and its exercise. Get them right first time to test out; "
        "open the full lesson where you slip.",
    ),
}
KNOWS_INFO = {
    "new": ("New to {name}", "Start with the module on how {name} runs your code. First attempts get a longer target."),
    "used": ("I use {name} already", "The module on {name} itself becomes optional."),
}
DEFAULT_LEVEL = "standard"
ANSWER_KINDS = ("predict", "quiz", "arrange", "explain")
REVIEW_PER_LESSON = 3
REVIEW_MAX = 9
FINISHED = ("done", "tested_out")
PLAN_MODES = {
    "study": "Full lessons",
    "check": "Check first",
    "skip": "Skip",
}
# The planner fits the lessons that are left to the weeks and hours a learner has. A lesson's own estimate is for a
# first careful reading; a learner who starts from scratch takes longer, and one who only checks takes less.
PLAN_FACTOR = {"new": 1.25, "standard": 1.0, "refresh": 0.6}
PLAN_REVIEW_SHARE = 0.1  # of every week, kept free for the reviews that come back
PLAN_HOURS = (0.5, 60.0)  # hours a week that a plan accepts
PLAN_WEEKS = (1, 52)
PATTERN_ROUND = 6  # items in one round of "which technique fits?"
PATTERN_MIN = 3  # no mixing with fewer items, or with items from a single lesson


# ----------------------------------------------------------------------------- state helpers


def _learn(state: dict) -> dict:
    learn = state.setdefault("learn", {})
    learn.setdefault("level", None)
    learn.setdefault("lessons", {})
    return learn


def _rec(state: dict, lesson_id: str) -> dict:
    rec = _learn(state)["lessons"].setdefault(lesson_id, {})
    rec.setdefault("answers", {})
    return rec


def _peek(state: dict, lesson_id: str) -> dict:
    """A lesson's record for reading; an empty dict (not stored) when there is none."""
    return state.get("learn", {}).get("lessons", {}).get(lesson_id, {})


def level_of(state: dict) -> str:
    return state.get("learn", {}).get("level") or DEFAULT_LEVEL


def _passed_over(module: ls.Module, state: dict) -> bool:
    """True for a module that this learner need not take: it is about a language they know or do not use."""
    lang = st.lang(state)
    return module.passed_over(level_of(state), lang, st.knows(state, lang))


def _begun(lesson: ls.Lesson, state: dict) -> bool:
    """Something was answered or solved; opening a lesson to have a look is not a start."""
    return bool(_peek(state, lesson.id).get("answers")) or any(_passes(state, b["id"]) for b in lesson.exercises())


def get_lesson(lesson_id: str) -> ls.Lesson:
    try:
        return ls.load_course().find(lesson_id)
    except KeyError:
        raise svc.ServiceError(f"No lesson with id {lesson_id!r}") from None


def _course(state: dict) -> ls.Course:
    """The course as this learner sees it: without the modules that belong to a language they do not use now."""
    return ls.load_course().for_lang(st.lang(state))


def _passes(state: dict, ex_id: str) -> list[dict]:
    """The passes of an exercise, in whatever language: a lesson is done once its idea has been written in one."""
    return st.passes_in_any_language(state, ex_id)


def _dt(iso: str) -> datetime:
    return datetime.fromisoformat(iso)


# ----------------------------------------------------------------------------- status, completion, reviews due


def progress_of(lesson: ls.Lesson, state: dict) -> dict:
    answers = _peek(state, lesson.id).get("answers", {})
    questions = lesson.graded()
    writes = lesson.required()
    return {
        "questions": {"done": sum(bool(answers.get(b["key"], {}).get("ok")) for b in questions), "total": len(questions)},
        "exercises": {"done": sum(bool(_passes(state, b["id"])) for b in writes), "total": len(writes)},
    }


def status_of(lesson: ls.Lesson, state: dict) -> str:
    """new | learning | done | tested_out | skipped"""
    rec = _peek(state, lesson.id)
    if rec.get("done"):
        return "tested_out" if rec.get("tested_out") else "done"
    if rec.get("skipped"):
        return "skipped"
    if rec.get("answers") or rec.get("studied") or any(_passes(state, b["id"]) for b in lesson.exercises()):
        return "learning"
    return "new"


def sync(state: dict) -> bool:
    """Mark lessons done once all their questions are resolved and their 'write' exercises pass. True if changed."""
    changed = False
    for lesson in ls.load_course().lessons:
        if _peek(state, lesson.id).get("done"):
            continue
        prog = progress_of(lesson, state)
        q, e = prog["questions"], prog["exercises"]
        if q["total"] == 0 or q["done"] < q["total"] or e["done"] < e["total"]:
            continue
        rec = _rec(state, lesson.id)
        clean = all(rec["answers"][b["key"]].get("first_ok") for b in lesson.graded())
        for b in lesson.required():
            first = _passes(state, b["id"])[0]
            clean = clean and not first.get("hints") and not first.get("solution_seen")
        rec["done"] = st.now().isoformat()
        rec["tested_out"] = bool(clean and not rec.get("studied"))
        rec.pop("skipped", None)
        changed = True
    return changed


def due_date(lesson: ls.Lesson, state: dict) -> datetime | None:
    """When the lesson's questions come back: 3, 7, 21, 60 days after clean reviews, 2 days after a shaky one.
    Passing a gym exercise the lesson leads to counts as practice and restarts the wait."""
    rec = _peek(state, lesson.id)
    if not rec.get("done"):
        return None
    reviews = rec.get("reviews", [])
    run = 0
    for r in reversed(reviews):
        if r["right"] < r["total"]:
            break
        run += 1
    shaky = bool(reviews) and reviews[-1]["right"] < reviews[-1]["total"]
    days = st.SHAKY_REVIEW_DAYS if shaky else st.REVIEW_DAYS[min(run, len(st.REVIEW_DAYS) - 1)]
    base = max([_dt(rec["done"])] + [_dt(r["date"]) for r in reviews[-1:]])
    for ex_id in lesson.leads_to:
        for p in _passes(state, ex_id)[-1:]:
            base = max(base, _dt(p["date"]))
    return base + timedelta(days=days)


def reviews_due(state: dict) -> list[tuple[datetime, ls.Lesson]]:
    now = st.now()
    due = [(d, lesson) for lesson in _course(state).lessons if (d := due_date(lesson, state)) and d <= now]
    return sorted(due, key=lambda pair: pair[0])


def last_part(state: dict) -> str:
    """The part of the course the learner worked on last (the first part when nothing was begun)."""
    course = _course(state)
    best, when = next(iter(course.parts()), next(iter(ls.PARTS))), ""
    for m in course.modules:
        for lesson in m.lessons:
            rec = _peek(state, lesson.id)
            dates = [str(rec.get(k) or "") for k in ("studied", "done")] + [str(a.get("last") or "") for a in rec.get("answers", {}).values()]
            if max(dates) > when:
                best, when = m.part, max(dates)
    return best


def next_lesson(state: dict, part: str | None = None) -> ls.Lesson | None:
    """The first lesson that is not finished or skipped, in one part of the course (when none is named: in the one
    the learner worked on last, and once that is done in any); modules optional for the learner's level are passed
    over unless the learner has started them."""
    course = _course(state)
    if part is None:
        here = last_part(state)
        found = (next_lesson(state, p) for p in sorted(course.parts(), key=lambda p: p != here))
        return next((lesson for lesson in found if lesson), None)
    for module in course.modules:
        if module.part != part:
            continue
        for lesson in module.lessons:
            status = status_of(lesson, state)
            if status in FINISHED or status == "skipped":
                continue
            if _passed_over(module, state) and not _begun(lesson, state):
                continue
            return lesson
    return None


# ----------------------------------------------------------------------------- views


def lesson_summary(lesson: ls.Lesson, state: dict) -> dict:
    due = due_date(lesson, state)
    return {
        "id": lesson.id,
        "title": lesson.title,
        "module": lesson.module,
        "minutes": lesson.minutes,
        "tier": lesson.tier,
        "kind": lesson.kind,
        "summary": lesson.summary,
        "status": status_of(lesson, state),
        "progress": progress_of(lesson, state),
        "requires": list(lesson.requires),
        "leads_to": list(lesson.leads_to),
        "due": due.isoformat() if due else None,
        "review_due": bool(due and due <= st.now()),
    }


def _counted(modules, state: dict) -> list[ls.Lesson]:
    """The lessons that totals are made of: without those on a language that the learner does not use, unless begun."""
    lang = st.lang(state)
    return [x for m in modules for x in m.lessons if lang not in m.optional_in or _begun(x, state)]


def counts(state: dict) -> dict:
    lessons = _counted(_course(state).modules, state)
    return {"done": sum(status_of(x, state) in FINISHED for x in lessons), "total": len(lessons)}


def counts_by_module(state: dict) -> list[dict]:
    """How far each module of this learner's course is, with its next lesson."""
    out = []
    for m in _course(state).modules:
        left = [x for x in m.lessons if status_of(x, state) not in FINISHED]
        out.append(
            {
                "id": m.id, "title": m.title, "part": m.part, "optional": bool(_optional(m, state)),
                "done": len(m.lessons) - len(left), "total": len(m.lessons), "next": left[0].id if left else None,
            }  # fmt: skip
        )
    return out


def _optional(m: ls.Module, state: dict) -> str:
    """Why this learner may pass over a module; empty when they should not."""
    lang = st.lang(state)
    if not _passed_over(m, state):
        return ""
    if lang in m.optional_in:
        return f"optional when you use {LANGS[lang].name}"
    return f"optional: you know {LANGS[lang].name}" if st.knows(state, lang) else "optional at your level"


def levels_view(state: dict) -> dict:
    """The two questions that place a learner, with the answers given so far."""
    lang = st.lang(state)
    name = LANGS[lang].name
    return {
        "level": state.get("learn", {}).get("level"),
        "levels": [{"id": k, "label": label, "about": about} for k, (label, about) in LEVEL_INFO.items()],
        "knows": {
            "lang": lang,
            "name": name,
            "value": st.knows(state, lang),
            "options": [{"id": k, "label": label.format(name=name), "about": about.format(name=name)} for k, (label, about) in KNOWS_INFO.items()],
        },
    }


def course_map() -> dict:
    svc.check_no_mock("Learn mode")
    state = st.load()
    if sync(state):
        st.save(state)
    course = _course(state)
    modules = []
    for m in course.modules:
        items = [lesson_summary(lesson, state) for lesson in m.lessons]
        modules.append(
            {
                "id": m.id,
                "title": m.title,
                "summary": m.summary,
                "intro": m.intro,
                "part": m.part,
                "optional": _optional(m, state),
                "lang": m.lang,
                "plan": state.get("learn", {}).get("plan", {}).get(m.id),
                "lessons": items,
                "done": sum(x["status"] in FINISHED for x in items),
                "total": len(items),
            }
        )
    nxt = next_lesson(state)
    first = next(iter(course.parts()), next(iter(ls.PARTS)))
    parts = []
    for part in course.parts():
        inside = _counted([m for m in course.modules if m.part == part], state)
        coming = next_lesson(state, part)
        parts.append(
            {
                "id": part,
                "title": ls.PARTS[part],
                "done": sum(status_of(x, state) in FINISHED for x in inside),
                "total": len(inside),
                "next": lesson_summary(coming, state) if coming else None,
                "placement": _placement_summary(_asked(state), state, part),
            }
        )
    return {
        "parts": parts,
        **levels_view(state),
        "modules": modules,
        "next": lesson_summary(nxt, state) if nxt else None,
        "reviews_due": len(reviews_due(state)),
        "patterns": patterns_summary(state),
        "placement": _placement_summary(_asked(state), state, first),
        **counts(state),
        "planner": plan_summary(state),
        "problems": list(course.problems),
    }


def set_level(level: str | None = None, knows: str | None = None) -> dict:
    """The level, what the learner knows of the language in use, or both; what is not given stays as it is."""
    if level is None and knows is None or level is not None and level not in LEVEL_INFO:
        raise svc.ServiceError(f"Unknown level {level!r}; choose one of: {', '.join(LEVEL_INFO)}")
    if knows is not None and knows not in KNOWS_INFO:
        raise svc.ServiceError(f"Unknown answer {knows!r}; choose one of: {', '.join(KNOWS_INFO)}")
    state = st.load()
    learn = _learn(state)
    if level is not None:
        learn["level"] = level
    if knows is not None:
        learn.setdefault("knows", {})[st.lang(state)] = knows
    st.save(state)
    return course_map()


def today_block(state: dict) -> dict:
    """What the Today page shows about lessons (no lock check: the page itself says a mock round is running)."""
    nxt = next_lesson(state)
    return {
        "next": lesson_summary(nxt, state) if nxt else None,
        "reviews_due": len(reviews_due(state)),
        "patterns": patterns_summary(state),
        "level": state.get("learn", {}).get("level"),
        "planner": plan_summary(state),
        **counts(state),
    }


# ----------------------------------------------------------------------------- planner: weeks and hours
# state["learn"]["planner"] = {"hours": hours a week, "weeks": how many, "deep": bool, "parts": the parts of the
# course it covers (all of them when absent), "start": when it was set}.
# Nothing else is stored: the schedule is worked out again from the lessons that are left every time it is shown,
# so it follows what the learner actually did.


def planned_minutes(lesson: ls.Lesson, state: dict) -> int:
    """How long the rest of a lesson will take this learner: its own estimate, stretched or shrunk by the level
    (a module that the placement plan opens as a check counts as a check), less the part already done."""
    factor = PLAN_FACTOR[level_of(state)]
    if state.get("learn", {}).get("plan", {}).get(lesson.module) == "check":
        factor = min(factor, PLAN_FACTOR["refresh"])
    prog = progress_of(lesson, state)
    total = prog["questions"]["total"] + 2 * prog["exercises"]["total"]  # an exercise weighs as much as two questions
    done = prog["questions"]["done"] + 2 * prog["exercises"]["done"]
    left = 1 - done / total if total else 1.0
    return max(5, round(lesson.minutes * factor * max(left, 0.15) / 5) * 5)


def _plan_lessons(state: dict, parts: list[str] | None = None) -> list[tuple[ls.Lesson, int]]:
    """The lessons that are still to do, in course order, each with the minutes it is planned for. Modules that
    are optional at the learner's level stay out unless the learner has started them; `parts` limits the list to
    some parts of the course."""
    out = []
    for module in _course(state).modules:
        if parts is not None and module.part not in parts:
            continue
        for lesson in module.lessons:
            status = status_of(lesson, state)
            if status in FINISHED or status == "skipped" or (_passed_over(module, state) and not _begun(lesson, state)):
                continue
            out.append((lesson, planned_minutes(lesson, state)))
    return out


def _half_hours(minutes: float) -> float:
    """Minutes as hours, rounded up to the next half hour."""
    return max(0.5, -(-minutes // 30) / 2)


def plan_view(state: dict | None = None) -> dict:
    """The learner's plan: the lessons that are left, week by week, within the hours they set; whether that fits
    the weeks they have, and what it would take if it does not. Without a plan: how much work is left, and how
    long it would take at a few paces."""
    if state is None:
        svc.check_no_mock("Learn mode")
        state = st.load()
    cfg = state.get("learn", {}).get("planner")
    known = _course(state).parts()
    chosen = [p for p in known if not cfg or p in cfg.get("parts", known)]
    left = _plan_lessons(state, chosen)
    core = sum(m for lesson, m in left if lesson.tier == "core")
    deep = sum(m for lesson, m in left if lesson.tier != "core")
    share = 1 - PLAN_REVIEW_SHARE
    parts = []
    for part in known:
        inside = left if part in chosen and len(chosen) == 1 else _plan_lessons(state, [part])
        minutes = {tier: sum(m for lesson, m in inside if (lesson.tier == "core") == (tier == "core")) for tier in ("core", "deep")}
        parts.append({"id": part, "title": ls.PARTS[part], "chosen": part in chosen, "lessons": len(inside), "minutes": minutes})
    base = {
        "parts": parts,
        "level": level_of(state),
        "factor": PLAN_FACTOR[level_of(state)],
        "review_share": PLAN_REVIEW_SHARE,
        "minutes": {"core": core, "deep": deep},
        "lessons": {"core": sum(lesson.tier == "core" for lesson, _ in left), "deep": sum(lesson.tier != "core" for lesson, _ in left)},
        "limits": {"hours": list(PLAN_HOURS), "weeks": list(PLAN_WEEKS)},
        # how many weeks the core lessons, and everything, would take at a few paces
        "paces": [{"hours": h, "core": int(-(-core // (h * 60 * share))), "all": int(-(-(core + deep) // (h * 60 * share)))} for h in (3, 5, 8, 12)],
    }
    if not cfg:
        return {"set": False, **base}

    now = st.now()
    start = _dt(cfg["start"])
    week_now = max(0, (now - start).days // 7)  # 0 in the first week of the plan
    weeks_left = max(0, cfg["weeks"] - week_now)
    per_week = cfg["hours"] * 60 * share
    week_start = start + timedelta(days=7 * week_now)
    done_now = []  # what was finished since this week began: it used up part of the week
    for lesson in (x for m in _course(state).modules if m.part in chosen for x in m.lessons):
        done = _peek(state, lesson.id).get("done")
        if done and _dt(done) >= week_start:
            done_now.append(lesson)
    spent = sum(max(5, round(lesson.minutes * PLAN_FACTOR[level_of(state)] / 5) * 5) for lesson in done_now)

    planned = [(lesson, m) for lesson, m in left if cfg["deep"] or lesson.tier == "core"]
    weeks: list[dict] = []
    room = max(0.0, per_week - spent)
    current: list[tuple[ls.Lesson, int]] = []

    def close() -> None:
        n = week_now + len(weeks)
        weeks.append(
            {
                "n": n + 1,
                "from": (start + timedelta(days=7 * n)).isoformat(),
                "now": n == week_now,
                "late": n >= cfg["weeks"],
                "minutes": sum(m for _, m in current),
                "lessons": [{**lesson_summary(lesson, state), "planned": m} for lesson, m in current],
            }
        )

    for lesson, m in planned:
        if current and m > room:  # the week is full: this lesson opens the next one
            close()
            current, room = [], per_week
        elif not current and m > room and not weeks and spent:  # this week is used up already
            close()
            room = per_week
        current.append((lesson, m))
        room -= m
    if current or not weeks:
        close()
    total = sum(m for _, m in planned)
    fits = bool(weeks) and not any(w["late"] for w in weeks)
    return {
        "set": True,
        **base,
        "hours": cfg["hours"],
        "weeks": cfg["weeks"],
        "deep": bool(cfg["deep"]),
        "start": cfg["start"],
        "end": (start + timedelta(days=7 * cfg["weeks"])).isoformat(),
        "week": min(week_now + 1, cfg["weeks"]),
        "over": weeks_left == 0,
        "weeks_left": weeks_left,
        "per_week": round(per_week),
        "spent": spent,
        "done_this_week": [{"id": lesson.id, "title": lesson.title} for lesson in done_now],
        "planned": total,
        "finished": not planned,
        "fits": fits,
        # what it takes to finish in the weeks that are left, and how long it takes at this pace
        "needed_hours": _half_hours((total + spent) / max(1, weeks_left) / share) if planned else 0,
        "weeks_needed": len(weeks) if planned else 0,
        "core_fits": fits or (cfg["deep"] and core + spent <= per_week * max(1, weeks_left)),
        "schedule": weeks,
        "left_out": [] if cfg["deep"] else [{**lesson_summary(lesson, state), "planned": m} for lesson, m in left if lesson.tier != "core"],
    }


def plan_summary(state: dict) -> dict:
    """The plan in one line, for the course map and the Today page."""
    v = plan_view(state)
    if not v["set"]:
        return {"set": False, "minutes": v["minutes"], "lessons": v["lessons"]}
    week = v["schedule"][0] if v["schedule"] and v["schedule"][0]["now"] else None
    return {
        "set": True,
        "hours": v["hours"],
        "weeks": v["weeks"],
        "week": v["week"],
        "over": v["over"],
        "fits": v["fits"],
        "finished": v["finished"],
        "needed_hours": v["needed_hours"],
        "spent": v["spent"],
        "per_week": v["per_week"],
        "this_week": [{"id": x["id"], "title": x["title"], "planned": x["planned"], "status": x["status"]} for x in (week["lessons"] if week else [])],
    }


def plan_set(hours, weeks, deep: bool = False, parts: list[str] | None = None) -> dict:
    """Set the plan (again): so many hours a week for so many weeks, counted from now, for all of the course or
    for some of its parts."""
    svc.check_no_mock("Learn mode")
    numbers = isinstance(hours, (int, float)) and not isinstance(hours, bool) and isinstance(weeks, int) and not isinstance(weeks, bool)
    if not numbers or not PLAN_HOURS[0] <= hours <= PLAN_HOURS[1] or not PLAN_WEEKS[0] <= weeks <= PLAN_WEEKS[1]:
        raise svc.ServiceError(
            f"A plan needs hours a week ({PLAN_HOURS[0]:g} to {PLAN_HOURS[1]:g}) and a number of weeks ({PLAN_WEEKS[0]} to {PLAN_WEEKS[1]})."
        )
    known = ls.load_course().parts()
    parts = known if parts is None else parts
    if not isinstance(parts, list) or not parts or any(p not in known for p in parts):
        raise svc.ServiceError(f"A plan covers at least one part of the course: {', '.join(known)}")
    state = st.load()
    _learn(state)["planner"] = {"hours": float(hours), "weeks": weeks, "deep": bool(deep), "parts": [p for p in known if p in parts], "start": st.now().isoformat()}
    st.save(state)
    return plan_view(state)


def plan_clear() -> dict:
    svc.check_no_mock("Learn mode")
    state = st.load()
    _learn(state).pop("planner", None)
    st.save(state)
    return plan_view(state)


_reference_cache: dict[str, dict] = {}


def _reference(b: dict) -> dict:
    """What the code of a predict or arrange block prints (cached: lesson code is deterministic)."""
    code = b["code"]
    hit = _reference_cache.get(code)
    if hit is None:
        hit = run_snippet(code, lang=b.get("lang", "python"))
        if hit["ok"]:
            _reference_cache[code] = hit
    return hit


def _state_of(answer: dict | None) -> dict | None:
    return {"tries": answer["tries"], "ok": answer["ok"], "first_ok": answer["first_ok"]} if answer else None


def _revealed(b: dict) -> dict:
    """The parts of a block that are only sent once it is resolved."""
    kind = b["kind"]
    if kind == "predict":
        return {"expected": ls.normalise_output(_reference(b)["stdout"]), "explain": b["explain"]}
    if kind in ("quiz", "pattern"):
        return {
            "answer_index": next((i for i, o in enumerate(b["options"]) if o["correct"]), None),
            "feedback": [o["feedback"] for o in b["options"]],
            "explain": b["explain"],
        }
    if kind == "arrange":
        return {"solution": b["lines"], "explain": b["explain"]}
    if kind == "explain":
        return {"model": b["model"]}
    return {}


def _exercise_view(b: dict, state: dict) -> dict:
    out = {"kind": "exercise", "key": b["key"], "id": b["id"], "role": b["role"], "text": b["text"]}
    try:
        ex = find(b["id"], st.lang(state))
    except KeyError:
        return {**out, "title": "(missing exercise)", "minutes": 0, "status": "broken", "passed": False}
    if b["role"] == "build":  # a lab: its steps, with what the last test run said about each
        out["steps"] = svc.lab_steps(ex, state.get("exercises", {}).get(ex.id))
    passed_in = [LANGS[k].name for k in ex.languages() if state.get("exercises", {}).get(ex.in_lang(k).id, {}).get("passes")]
    return {
        **out, "id": ex.id, "lang": ex.lang, "title": ex.title, "minutes": ex.minutes, "status": svc.status(ex, state),
        "passed": bool(passed_in), "passed_in": passed_in,
    }


def public_block(b: dict, state: dict, answers: dict, fresh: bool = False) -> dict:
    """A block as the page gets it: answers and explanations are held back until the block is resolved."""
    kind = b["kind"]
    if kind == "exercise":
        return _exercise_view(b, state)
    out = {"kind": kind, "key": b["key"]}
    if kind == "md":
        return {**out, "text": b["text"]}
    if kind == "note":
        return {**out, "title": b["title"], "text": b["text"]}
    if kind == "run":
        return {**out, "code": b["code"], "lang": b.get("lang", "python")}
    if kind == "trace":  # the steps are fetched when the learner starts stepping (trace_steps)
        return {
            **out,
            "prompt": b["prompt"],
            "code": tracer.display_code(b["code"]),
            "explain": b["explain"],
            "asks": len(tracer.ask_markers(b["code"])),
        }
    answer = None if fresh else answers.get(b["key"])
    out["state"] = _state_of(answer)
    out["prompt"] = b["prompt"]
    if kind in ("predict", "arrange"):
        out["lang"] = b.get("lang", "python")
    if kind == "hand":  # the program stays here; the page gets one drawing at a time (hand_start, hand_move)
        verbs = {m["verb"] for m in tracer.act_markers(b["code"])[0].values()}
        out["verb"] = sorted(verbs)[0] if verbs else "pick"
        if answer and answer.get("ok"):
            out["explain"] = b["explain"]
        return out
    if kind == "predict":
        out["code"] = b["code"]
    elif kind in ("quiz", "pattern"):
        out["options"] = [o["text"] for o in b["options"]]
    elif kind == "arrange":
        out["lines"] = [{"i": i, "text": b["lines"][i]} for i in ls.arrange_order(b)]
    if answer and answer.get("ok"):
        out.update(_revealed(b))
    return out


def _named(lesson_ids, state: dict) -> list[dict]:
    course = ls.load_course()
    out = []
    for lesson_id in lesson_ids:
        try:
            lesson = course.find(lesson_id)
        except KeyError:
            continue
        out.append({"id": lesson.id, "title": lesson.title, "status": status_of(lesson, state)})
    return out


def _gym_links(ex_ids, state: dict) -> list[dict]:
    out = []
    for ex_id in ex_ids:
        try:
            ex = find(ex_id, st.lang(state))
        except KeyError:
            continue
        done = bool(state.get("exercises", {}).get(ex.id, {}).get("passes"))
        out.append({"id": ex.id, "title": ex.title, "difficulty": ex.difficulty, "minutes": ex.minutes, "passed": done})
    return out


def _sheet_for(module: ls.Module, lang: str) -> str:
    """The cheat sheet that opens beside a lesson."""
    if module.part == "tensors":
        return "numpy" if module.id[:2] in ("16", "17") else "pytorch"
    return module.lang or lang


def lesson_view(lesson: ls.Lesson, state: dict, mode: str) -> dict:
    module = ls.load_course().module(lesson.module)
    course = _course(state) if module.lang in (None, st.lang(state)) else ls.load_course()
    rec = _peek(state, lesson.id)
    answers = rec.get("answers", {})
    blocks = lesson.shown(st.lang(state))
    native = lesson.native(st.lang(state))  # the same program in the language in use, for the page to offer beside it
    if mode == "check":  # test-out view: the questions and the 'write' exercises, without the teaching
        blocks = tuple(b for b in blocks if b["kind"] in ls.GRADED_KINDS or (b["kind"] == "exercise" and b["role"] in ls.REQUIRED_ROLES))
    order = [x.id for x in course.lessons]
    pos = order.index(lesson.id)
    return {
        **lesson_summary(lesson, state),
        "module_title": module.title,
        "path": lesson.relpath,
        "mode": mode,
        "studied": bool(rec.get("studied")),
        "learner_level": level_of(state),
        "cheatsheet": _sheet_for(module, st.lang(state)),
        "blocks": [public_block(b, state, answers) | _native(native.get(b["key"])) for b in blocks],
        "requires": _named(lesson.requires, state),
        "leads_to": _gym_links(lesson.leads_to, state),
        "prev": order[pos - 1] if pos > 0 else None,
        "next": order[pos + 1] if pos + 1 < len(order) else None,
    }


def _native(b: dict | None) -> dict:
    return {"native": {"key": b["key"], "lang": b["lang"], "code": b["code"]}} if b else {}


def open_lesson(lesson_id: str, mode: str | None = None) -> dict:
    """The lesson as a list of blocks. mode 'lesson' shows everything; 'check' shows only what tests you out.
    Without a mode, learners on the 'refresh' level get the check first, everyone else the lesson."""
    svc.check_no_mock("Learn mode")
    lesson = get_lesson(lesson_id)
    state = st.load()
    rec = _rec(state, lesson_id)
    if mode not in ("lesson", "check"):
        fresh = not rec.get("studied") and not rec.get("done")
        check_first = level_of(state) == "refresh" or state.get("learn", {}).get("plan", {}).get(lesson.module) == "check"
        mode = "check" if check_first and fresh else "lesson"
    if mode == "lesson" and not rec.get("studied"):
        rec["studied"] = st.now().isoformat()
    sync(state)
    st.save(state)
    return lesson_view(lesson, state, mode)


def set_skipped(lesson_id: str, skipped: bool) -> dict:
    lesson = get_lesson(lesson_id)
    state = st.load()
    rec = _rec(state, lesson_id)
    if skipped and not rec.get("done"):
        rec["skipped"] = True
    else:
        rec.pop("skipped", None)
    st.save(state)
    return lesson_summary(lesson, state)


def run_code(code: str, lang: str = "python") -> dict:
    if not code.strip():
        raise svc.ServiceError("There is no code to run.")
    if lang not in LANGS:
        raise svc.ServiceError(f"Unknown language {lang!r}")
    return run_snippet(code, lang=lang)


# ----------------------------------------------------------------------------- grading


def _cannot_run(b: dict) -> str:
    lang = b.get("lang", "python")
    if lang != "python":
        try:
            compiler(lang)
        except ToolchainError as exc:
            return str(exc)
    return "This question's code does not run (python gym.py selfcheck learn shows why)."


def _grade(b: dict, payload: dict) -> tuple[bool, dict]:
    """(correct, extra fields for the reply) for one submitted answer."""
    kind = b["kind"]
    if kind == "predict":
        ref = _reference(b)
        if not ref["ok"]:
            raise svc.ServiceError(_cannot_run(b))
        expected = ls.loose_output(ref["stdout"])
        got = ls.loose_output(str(payload.get("answer", "")))
        if not got:
            raise svc.ServiceError("Type what the program prints first.")
        extra = {}
        if got == expected:
            return True, extra
        n = len(expected.splitlines())
        if got.casefold() == expected.casefold():
            extra["hint"] = "Right idea. Check the capital letters" + (": Python prints True, False and None." if b.get("lang", "python") == "python" else ".")
        elif len(got.splitlines()) != n:
            extra["hint"] = f"The program prints {n} line{'s' if n != 1 else ''}."
        return False, extra
    if kind in ("quiz", "pattern"):
        choice = payload.get("choice")
        if not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice < len(b["options"]):
            raise svc.ServiceError("Pick one of the options.")
        option = b["options"][choice]
        return option["correct"], {"choice": choice, "feedback_for_choice": option["feedback"]}
    if kind == "arrange":
        order = payload.get("order")
        n = len(b["lines"])
        if not isinstance(order, list) or sorted(order) != list(range(n)):
            raise svc.ServiceError("Send every line exactly once.")
        program = "\n".join(b["lines"][i] for i in order)
        if program == b["code"]:
            return True, {}
        ref, got = _reference(b), run_snippet(program, lang=b.get("lang", "python"))
        same = got["ok"] and ref["ok"] and ls.normalise_output(got["stdout"]) == ls.normalise_output(ref["stdout"])
        if same:
            return True, {}
        if got["timed_out"]:
            return False, {"output": "", "error": "In this order the program does not finish."}
        return False, {"output": got["stdout"][-2000:], "error": got["error"][-2000:], "wanted": ls.normalise_output(ref["stdout"])[-2000:]}
    return bool(payload.get("self_ok")), {}  # explain: graded by the learner against the model answer


def answer(lesson_id: str, key: str, payload: dict, lock=None) -> dict:
    """Grade one answer and record it. payload: {answer} | {choice} | {order} | {self_ok}; {reveal: true} gives up
    (or, for an explain block, shows the model answer before self-grading); {review: true} marks a review answer.
    Grading may run code, so it happens before `lock` (the GUI's state lock) is taken for the bookkeeping."""
    lesson = get_lesson(lesson_id)
    try:
        b = lesson.block(key)
    except KeyError:
        raise svc.ServiceError("That question is no longer part of the lesson. Reload the page.") from None
    kind = b["kind"]
    if kind not in ANSWER_KINDS:
        raise svc.ServiceError("That block takes no answer.")
    review, reveal = bool(payload.get("review")), bool(payload.get("reveal"))
    if kind == "explain" and reveal:  # step one of an explain block: show the model, record nothing yet
        return {"kind": kind, "key": key, "correct": None, "resolved": False, **_revealed(b)}
    if kind == "quiz" and reveal:
        raise svc.ServiceError("Try another option: its feedback tells you what to reconsider.")
    correct, extra = (False, {}) if reveal else _grade(b, payload)

    with lock or contextlib.nullcontext():
        state = st.load()
        rec = _rec(state, lesson_id)
        before = status_of(lesson, state)
        if review:
            run = rec.setdefault("review_run", {})
            if key in rec.get("review_keys", []):
                run.setdefault(key, bool(correct))
            resolved, answer_state = True, None  # one attempt per review question: always show the answer afterwards
        else:
            a = rec["answers"].setdefault(key, {"tries": 0, "ok": False, "first_ok": False})
            if a["tries"] == 0:
                a["first_ok"] = bool(correct)
            a["tries"] += 1
            a["ok"] = bool(a["ok"] or correct or reveal or kind == "explain")
            a["last"] = st.now().isoformat()
            resolved, answer_state = a["ok"], _state_of(a)
            sync(state)
        st.save(state)

    out = {"kind": kind, "key": key, "correct": bool(correct), "resolved": resolved, "state": answer_state, **extra}
    if resolved:
        out.update(_revealed(b))
    if not review:
        out["lesson"] = lesson_summary(lesson, state)
        out["just_done"] = before not in FINISHED and out["lesson"]["status"] in FINISHED
    return out


# ----------------------------------------------------------------------------- spaced reviews


def review_start() -> dict:
    """Up to REVIEW_MAX questions from the lessons that are due, missed ones first, interleaved across lessons."""
    svc.check_no_mock("Lesson review")
    state = st.load()
    sync(state)
    for rec in _learn(state)["lessons"].values():
        rec.pop("review_run", None)
        rec.pop("review_keys", None)
    per_lesson: list[list[dict]] = []
    total = 0
    for _, lesson in reviews_due(state):
        if total >= REVIEW_MAX:
            break
        rec = _rec(state, lesson.id)
        answers = rec["answers"]
        pool = sorted(lesson.questions(), key=lambda b: (bool(answers.get(b["key"], {}).get("first_ok")), random.random()))
        picked = pool[: min(REVIEW_PER_LESSON, REVIEW_MAX - total)]
        if not picked:
            continue
        rec["review_keys"] = [b["key"] for b in picked]
        rec["review_run"] = {}
        total += len(picked)
        per_lesson.append(
            [{"lesson": {"id": lesson.id, "title": lesson.title}, "block": public_block(b, state, {}, fresh=True)} for b in picked]
        )
    st.save(state)
    items = [item for group in zip_longest(*per_lesson) for item in group if item is not None]
    return {"items": items, "lessons": len(per_lesson)}


def review_finish() -> dict:
    """Record the review of every lesson whose questions were all answered; the others stay due."""
    state = st.load()
    course = ls.load_course()
    done = []
    for lesson_id, rec in _learn(state)["lessons"].items():
        keys, run = rec.pop("review_keys", None), rec.pop("review_run", None)
        if not keys or run is None or any(k not in run for k in keys):
            continue
        right = sum(bool(run[k]) for k in keys)
        rec.setdefault("reviews", []).append({"date": st.now().isoformat(), "right": right, "total": len(keys)})
        try:
            lesson = course.find(lesson_id)
        except KeyError:
            continue
        due = due_date(lesson, state)
        done.append({"id": lesson_id, "title": lesson.title, "right": right, "total": len(keys), "next": due.isoformat() if due else None})
    st.save(state)
    return {"lessons": done}


# ----------------------------------------------------------------------------- stepping through a program

_trace_cache: dict[str, dict] = {}


def _trace(b: dict) -> dict:
    """The recorded run of a trace block (cached: lesson code is deterministic)."""
    hit = _trace_cache.get(b["code"])
    if hit is None:
        hit = tracer.trace_snippet(b["code"])
        if hit["ok"] and not hit["truncated"]:
            _trace_cache[b["code"]] = hit
    if hit["timed_out"] or hit["truncated"] or not hit["ok"]:
        raise svc.ServiceError("This program cannot be stepped through (python gym.py selfcheck learn shows why).")
    return hit


def _trace_block(lesson_id: str, key: str, kind: str = "trace") -> dict:
    lesson = get_lesson(lesson_id)
    try:
        b = lesson.block(key)
    except KeyError:
        raise svc.ServiceError("That block is no longer part of the lesson. Reload the page.") from None
    if b["kind"] != kind:
        raise svc.ServiceError("That block has no steps." if kind == "trace" else "That block is not a by-hand exercise.")
    return b


def trace_steps(lesson_id: str, key: str) -> dict:
    """Every step of a trace block, for the step-through view. The answers to its questions stay here: a step that
    asks carries only {"expr": ...}, and trace_check grades what the learner types."""
    b = _trace_block(lesson_id, key)
    t = _trace(b)
    opts = b["options"]
    io = tracer.table_io(t["steps"], b["code"], opts["table"])
    steps = []
    for k, step in enumerate(t["steps"]):
        ask = step.get("ask")
        step = {k2: v for k2, v in step.items() if k2 != "ask"}
        if ask and "text" in ask:
            step["ask"] = {"expr": ask["expr"]}
        if io[k]:
            step["io"] = io[k]
        steps.append(step)
    pointers = {seq: list(names) for seq, names in tracer.pointer_map(b["code"]).items()}
    for seq, names in opts["marks"].items():
        have = pointers.setdefault(seq, [])
        have.extend(n for n in names if n not in have)
    return {
        "key": key,
        "steps": steps,
        "output": t["output"],
        "pointers": pointers,
        "spans": opts["spans"],
        "stack": opts["stack"],
        "queue": opts["queue"],
        "hide": opts["hide"],
        "heap": opts["heap"],
        "calls": tracer.call_tree(t["steps"], opts["calls"]) if opts["calls"] else None,
        **_drawings(opts, t, tracer.cell_map(b["code"])),
    }


def _drawings(opts: dict, t: dict, read_off: dict | None = None) -> dict:
    """What the page needs to draw grids, tables, graphs, forests and intervals: which variables, the positions
    in each grid (those of cell= and, in a trace, those read off the code), and where the nodes of a graph stand."""
    grids = list(dict.fromkeys(opts["grid"] + opts["table"] + tracer.array_names(t["steps"])))
    cells = {seq: [list(pair) for pair in pairs] for seq, pairs in opts["cells"].items()}
    for seq, pairs in (read_off or {}).items():
        if seq in grids:
            have = cells.setdefault(seq, [])
            have.extend(pair for pair in pairs if pair not in have)
    return {
        "grid": grids,
        "table": opts["table"],
        "cells": cells,
        "shade": opts["shade"],
        "labels": opts["labels"],
        "graph": {name: layout for name in opts["graph"] if (layout := tracer.graph_layout(t["steps"], name))},
        "values": opts["values"],
        "forest": opts["forest"],
        "intervals": opts["intervals"],
    }


def trace_check(lesson_id: str, key: str, step, answer: str = "", reveal: bool = False) -> dict:
    """Grade the learner's prediction at one stop of a trace. Nothing is recorded: a trace is practice."""
    t = _trace(_trace_block(lesson_id, key))
    if not isinstance(step, int) or isinstance(step, bool) or not 0 <= step < len(t["steps"]):
        raise svc.ServiceError("There is no such step.")
    ask = t["steps"][step].get("ask")
    if not ask or "text" not in ask:
        raise svc.ServiceError("There is no question at that step.")
    if not reveal and not str(answer).strip():
        raise svc.ServiceError("Type the value first, or ask to be shown.")
    return {"expr": ask["expr"], "text": ask["text"], "correct": bool(not reveal and tracer.same_answer(str(answer), ask["text"]))}


# ----------------------------------------------------------------------------- by-hand exercises
# The learner makes the moves of a program they never see: every line that ends in a '#! ...' comment is a move,
# and the drawing they click on is the recorded state just before that line runs. The page (or the terminal) gets
# one drawing at a time; which moves are right, and how many there are, stays here.

_hand_runs: dict[tuple[str, str], dict] = {}  # (lesson id, block key) -> {"at": the move that is due, "misses": n}


def _hand_stops(b: dict) -> tuple[dict, list[int]]:
    t = _trace(b)
    return t, [k for k, step in enumerate(t["steps"]) if "act" in step]


def _hand_view(b: dict, t: dict, stops: list[int], at: int) -> dict:
    """The drawing before move number `at` (counted from 0); after the last move, the state at the end."""
    step = t["steps"][stops[at]] if at < len(stops) else t["steps"][-1]
    opts = b["options"]
    state = tracer.hand_state(step, opts["show"], opts["keep"])
    pointers = {seq: list(names) for seq, names in opts["marks"].items()}
    # the positions that mark=, span= and cell= name are drawn in their list or grid even when the variable itself
    # is not shown, and so are the collections and tables that shade=, values= and labels= read
    wanted = {name for names in pointers.values() for name in names} | {s[k] for s in opts["spans"] for k in ("from", "to")}
    wanted |= {name for pairs in opts["cells"].values() for pair in pairs for name in pair}
    wanted |= {name for kind in ("shade", "values", "labels") for names in opts[kind].values() for name in names}
    values: dict[str, dict] = {}
    for f in step["frames"]:
        values.update({name: e for name, e in f["vars"] if name in wanted})
    shown = {name for name, _ in state["vars"]}
    return {
        "n": at,
        "vars": state["vars"],
        "objs": state["objs"],
        "text": tracer.structures_text(state["vars"], state["objs"], opts["grid"] + opts["table"]),
        "ints": {name: int(e["r"]) for name, e in sorted(values.items()) if e["t"] == "int"},
        "extra": {name: e for name, e in sorted(values.items()) if name not in shown},
        "pointers": pointers,
        "spans": opts["spans"],
        "stack": opts["stack"],
        "queue": opts["queue"],
        "heap": opts["heap"],
        **_drawings(opts, t),
    }


def hand_start(lesson_id: str, key: str) -> dict:
    """Begin (or begin again) a by-hand exercise: the first drawing."""
    svc.check_no_mock("Learn mode")
    b = _trace_block(lesson_id, key, "hand")
    t, stops = _hand_stops(b)
    _hand_runs[(lesson_id, key)] = {"at": 0, "misses": 0, "tries": 0}
    return {"key": key, "view": _hand_view(b, t, stops, 0)}


def _same_move(verb: str, given, wanted: list[dict]) -> bool:
    if not isinstance(given, list) or len(given) != len(wanted) or not all(isinstance(g, dict) for g in given):
        return False

    def norm(t: dict):
        # a cell of a list [name, index], of a grid [name, row, column], or a node of a graph [name, key]
        if "cell" in t and isinstance(t["cell"], list) and len(t["cell"]) in (2, 3):
            return ("cell", str(t["cell"][0]), *(repr(x) for x in t["cell"][1:]))
        return ("obj", t["obj"]) if "obj" in t else ("none",) if t.get("none") else ("?",)

    got, want = [norm(t) for t in given], [norm(t) for t in wanted]
    return sorted(got) == sorted(want) if verb == "swap" else got == want


def hand_move(lesson_id: str, key: str, n, payload: dict, lock=None) -> dict:
    """One move of a by-hand exercise. payload: {"targets": [...]} (what was clicked: {"obj": id}, {"cell":
    [name, index]} or {"none": true}), {"done": true} (nothing is left to do) or {"reveal": true} (show the move).
    A right move, and a revealed one, return the next drawing; the run is recorded when "done" is right."""
    b = _trace_block(lesson_id, key, "hand")
    t, stops = _hand_stops(b)
    run = _hand_runs.get((lesson_id, key))
    if run is None or n != run["at"]:
        raise svc.ServiceError("This by-hand exercise was restarted somewhere else. Start it again.")
    left = run["at"] < len(stops)
    done, reveal = bool(payload.get("done")), bool(payload.get("reveal"))
    wanted = t["steps"][stops[run["at"]]]["act"]["targets"] if left else []
    verb = t["steps"][stops[run["at"]]]["act"]["verb"] if left else ""
    if left and done:
        run["misses"] += 1
        return {"correct": False, "message": "There is more to do: look at the drawing again."}
    if left:
        right = not reveal and _same_move(verb, payload.get("targets"), wanted)
        if not right and not reveal:
            run["misses"] += 1
            run["tries"] += 1
            return {"correct": False, "tries": run["tries"], "message": "Not that one. Say to yourself what the next step has to do, then try again."}
        run["misses"] += int(reveal)
        run["at"] += 1
        run["tries"] = 0
        return {"correct": right, "revealed": reveal, "move": wanted, "view": _hand_view(b, t, stops, run["at"])}
    if not done and not reveal:
        run["misses"] += 1
        return {"correct": False, "message": "Nothing is left to do: finish with Done."}

    lesson = get_lesson(lesson_id)
    with lock or contextlib.nullcontext():
        state = st.load()
        rec = _rec(state, lesson_id)
        before = status_of(lesson, state)
        a = rec["answers"].setdefault(key, {"tries": 0, "ok": False, "first_ok": False})
        if a["tries"] == 0:
            a["first_ok"] = run["misses"] == 0
        a["tries"] += 1
        a["ok"] = True
        a["last"] = st.now().isoformat()
        sync(state)
        st.save(state)
    summary = lesson_summary(lesson, state)
    _hand_runs.pop((lesson_id, key), None)
    return {
        "finished": True,
        "correct": run["misses"] == 0,
        "misses": run["misses"],
        "moves": len(stops),
        "state": _state_of(a),
        "explain": b["explain"],
        "lesson": summary,
        "just_done": before not in FINISHED and summary["status"] in FINISHED,
    }


def hand_names(view: dict, move: list[dict]) -> list[str]:
    """The things of a move as the learner would name them: a cell `h[2]`, `g[1][3]` or `x[1, 3]`, a node of a graph by its
    key, a node object by its value, None."""

    def name(t: dict) -> str:
        if "cell" in t:
            seq, *where = t["cell"]
            if seq in view.get("graph", {}):
                return str(where[0])
            if any(n == seq and e["t"] == "array" for n, e in view["vars"]):
                return f"{seq}[{', '.join(map(str, where))}]"
            return seq + "".join(f"[{x}]" for x in where)
        return "None" if t.get("none") else (view["objs"].get(str(t.get("obj")), {}).get("v") or "a node")

    return [name(t) for t in move]


def hand_moves(lesson_id: str, key: str) -> list[dict]:
    """For authors: every move of a by-hand exercise with the drawing in words ({"verb", "names", "text"})."""
    b = _trace_block(lesson_id, key, "hand")
    t, stops = _hand_stops(b)
    out = []
    for at, k in enumerate(stops):
        view = _hand_view(b, t, stops, at)
        act = t["steps"][k]["act"]
        out.append({"verb": act["verb"], "names": hand_names(view, act["targets"]), "text": view["text"], "line": t["steps"][k]["line"]})
    out.append({"verb": "", "names": [], "text": _hand_view(b, t, stops, len(stops))["text"], "line": 0})
    return out


def hand_targets(view: dict, verb: str, text: str) -> list[dict]:
    """What was typed in the terminal as the things to click: a node by the value it shows, a cell as `h[2]` (or
    just `2` when nothing but one list is drawn), a cell of a grid as `g[1][3]` (or `1,3` when one grid is all
    there is), a node of a graph by its key, `None` for the end of a chain."""
    grids = [name for name in view.get("grid", []) if tracer.grid_rows(dict(view["vars"]).get(name) or {"t": ""})]
    graphs = {name: {str(node): node for node, _, _ in layout["nodes"]} for name, layout in view.get("graph", {}).items()}
    pair = re.fullmatch(r"\(?\s*(\d+)\s*,\s*(\d+)\s*\)?", text.strip())
    if verb == "pick" and pair and len(grids) == 1:
        return [{"cell": [grids[0], int(pair[1]), int(pair[2])]}]
    words = re.sub(r"\[\s*(-?\d+)\s*,\s*(-?\d+)\s*\]", r"[\1|\2]", text).replace(",", " ").replace("->", " ").split()
    if len(words) != (1 if verb == "pick" else 2):
        raise svc.ServiceError("Type one thing." if verb == "pick" else "Type two things, with a space between them.")
    lists = [name for name, e in view["vars"] if e["t"] == "list" or (e["t"] == "array" and len(e["shape"]) == 1)]
    by_value = {o["v"].strip("'\""): int(k) for k, o in view["objs"].items()}
    out = []
    for word in words:
        cell = re.fullmatch(r"([A-Za-z_]\w*)\[(-?\d+)\](?:\[(-?\d+)\])?", word.replace("|", "]["))  # x[1, 2] as x[1][2]
        node = next(({"cell": [name, keys[word.strip("'\"")]]} for name, keys in graphs.items() if word.strip("'\"") in keys), None)
        if word.lower() == "none":
            out.append({"none": True})
        elif cell and cell[3] is not None and cell[1] in grids:
            out.append({"cell": [cell[1], int(cell[2]), int(cell[3])]})
        elif cell and cell[3] is None and cell[1] in lists:
            out.append({"cell": [cell[1], int(cell[2])]})
        elif node:
            out.append(node)
        elif word.strip("'\"") in by_value:
            out.append({"obj": by_value[word.strip("'\"")]})
        elif word.lstrip("-").isdigit() and len(lists) == 1 and not view["objs"]:
            out.append({"cell": [lists[0], int(word)]})
        else:
            raise svc.ServiceError(f"There is no {word!r} in the drawing.")
    return out


# ----------------------------------------------------------------------------- placement check


# Each part of the course has a check of its own. That of the first part is kept in learn["placement"], the others
# in learn["placement"]["parts"][part]; a run in progress knows its part ("placement_part").


def _asked(state: dict) -> ls.Course:
    """The course as far as the placement check is concerned: without what the learner's language makes optional."""
    lang = st.lang(state)
    course = _course(state)
    return ls.Course(tuple(m for m in course.modules if lang not in m.optional_in), course.problems)


def _part_of(course: ls.Course, part: str | None) -> str:
    parts = course.parts() or list(ls.PARTS)
    if part in (None, ""):
        return parts[0]
    if part not in parts:
        raise svc.ServiceError(f"The course has no part {part!r}; it has: {', '.join(parts)}")
    return part


def _placement_record(course: ls.Course, learn: dict, part: str, create: bool = False) -> dict:
    own = learn.setdefault("placement", {}) if create else learn.get("placement") or {}
    if part == _part_of(course, None):
        return own
    more = own.setdefault("parts", {}) if create else own.get("parts") or {}
    return more.setdefault(part, {}) if create else more.get(part) or {}


def _placement_summary(course: ls.Course, state: dict, part: str) -> dict:
    rec = _placement_record(course, state.get("learn", {}), part)
    questions = sum(len(m.placement) for m in course.modules if m.part == part)
    return {"questions": questions, "taken": rec.get("date"), "applied": rec.get("applied")}


def _placement_results(course: ls.Course, run: dict, part: str) -> dict:
    results = {}
    for m in course.modules:
        if not m.placement or m.part != part:
            continue
        answered = [run[k] for b in m.placement if (k := f"{m.id}/{b['key']}") in run]
        results[m.id] = {"right": sum(bool(x) for x in answered), "answered": len(answered), "total": len(m.placement)}
    return results


def _enough(course: ls.Course, run: dict, part: str) -> bool:
    """Stop early once two modules in a row were answered completely with nothing right: asking on would only
    discourage, and the result is already clear."""
    results = _placement_results(course, run, part)
    done = [r for r in results.values() if r["answered"] == r["total"]]
    left = any(r["answered"] < r["total"] for r in results.values())
    return left and len(done) >= 2 and done[-1]["right"] == 0 and done[-2]["right"] == 0


def _proposed_mode(result: dict | None) -> str:
    """All right: skip. At least half right: check first (questions and exercise, lesson on request). Else study."""
    if not result or result["answered"] < result["total"] or result["total"] == 0:
        return "study"
    if result["right"] == result["total"]:
        return "skip"
    return "check" if result["right"] * 2 >= result["total"] else "study"


def _proposed_level(course: ls.Course, proposed: dict) -> str:
    """Only the first part of the course says something about the level: it is the one with the beginner modules."""
    first = [m for m in course.modules if m.lessons and m.part == _part_of(course, None)]
    intro = [m for m in first if m.optional_for and m.lang is None]
    main = [m for m in first if not m.optional_for]
    if any(proposed.get(m.id) == "study" for m in intro):
        return "new"
    known = sum(proposed.get(m.id, "study") != "study" for m in main)
    return "refresh" if main and known * 2 >= len(main) else "standard"


def placement_start(part: str | None = None) -> dict:
    """The placement questions of one part of the course (the first unless named), module by module. Starting
    again discards an unfinished run."""
    svc.check_no_mock("The placement check")
    state = st.load()
    course = _asked(state)
    part = _part_of(course, part)
    _learn(state).update(placement_run={}, placement_part=part)
    st.save(state)
    items = [
        {"module": {"id": m.id, "title": m.title}, "block": public_block(b, state, {}, fresh=True)}
        for m in course.modules
        if m.part == part
        for b in m.placement
    ]
    return {"part": part, "items": items, "minutes": max(2, round(len(items) * 0.8))}


def placement_answer(module_id: str, key: str, payload: dict, lock=None) -> dict:
    """One try per question; {dont_know: true} is an honest "not yet" and counts as not right."""
    course = ls.load_course()
    try:
        module = course.module(module_id)
        b = next(x for x in module.placement if x["key"] == key)
    except (KeyError, StopIteration):
        raise svc.ServiceError("That question is no longer part of the placement check. Start it again.") from None
    correct, extra = (False, {}) if payload.get("dont_know") else _grade(b, payload)
    with lock or contextlib.nullcontext():
        state = st.load()
        run = _learn(state).setdefault("placement_run", {})
        run.setdefault(f"{module_id}/{key}", bool(correct))
        st.save(state)
    course = _asked(state)
    return {"kind": b["kind"], "key": key, "correct": bool(correct), "resolved": True, "state": None, **extra,
            **_revealed(b), "enough": _enough(course, run, module.part)}


def placement_view(state: dict | None = None, part: str | None = None) -> dict:
    """The result of the last placement check of one part of the course and the plan it proposes."""
    if state is None:  # asked for by the page or the terminal, not by placement_finish
        svc.check_no_mock("The placement check")
        state = st.load()
    course = _asked(state)
    learn = state.get("learn", {})
    part = _part_of(course, part)
    placement = _placement_record(course, learn, part)
    results = placement.get("results", {})
    proposed = {m.id: _proposed_mode(results.get(m.id)) for m in course.modules if m.lessons and m.part == part}
    current = learn.get("plan", {})
    first = part == _part_of(course, None)
    modules = []
    for m in course.modules:
        if m.id not in proposed:
            continue
        r = results.get(m.id) or {"right": 0, "answered": 0, "total": len(m.placement)}
        modules.append({
            "id": m.id,
            "title": m.title,
            "lessons": len(m.lessons),
            "minutes": sum(x.minutes for x in m.lessons),
            **r,
            "proposed": proposed[m.id],
            "mode": current.get(m.id, "study") if placement.get("applied") else proposed[m.id],
        })
    return {
        "part": {"id": part, "title": ls.PARTS[part], "sets_level": first},
        "taken": placement.get("date"),
        "applied": placement.get("applied"),
        "modules": modules,
        "level": _proposed_level(course, proposed) if first else level_of(state),
        "current_level": learn.get("level"),
        "levels": [{"id": k, "label": label, "about": about} for k, (label, about) in LEVEL_INFO.items()],
        "modes": [{"id": k, "label": v} for k, v in PLAN_MODES.items()],
    }


def placement_finish() -> dict:
    state = st.load()
    learn = _learn(state)
    course = _asked(state)
    run = learn.pop("placement_run", None) or {}
    part = learn.pop("placement_part", None)
    part = part if part in course.parts() else _part_of(course, None)
    rec = _placement_record(course, learn, part, create=True)
    rec.pop("applied", None)
    rec.update(date=st.now().isoformat(), results=_placement_results(course, run, part))
    st.save(state)
    return placement_view(state, part)


def placement_apply(plan: dict, level: str, part: str | None = None) -> dict:
    """Use a plan for one part of the course: the level, and for each module of that part whether its lessons are
    skipped, open check-first, or open in full. Only lessons that were not started are skipped, and a skip made by
    an earlier plan is undone. The plan of the other parts stays as it is."""
    if level not in LEVEL_INFO:
        raise svc.ServiceError(f"Unknown level {level!r}; choose one of: {', '.join(LEVEL_INFO)}")
    if not isinstance(plan, dict) or any(mode not in PLAN_MODES for mode in plan.values()):
        raise svc.ServiceError(f"A plan gives each module one of: {', '.join(PLAN_MODES)}")
    state = st.load()
    course = _asked(state)
    part = _part_of(course, part)
    inside = [m for m in course.modules if m.part == part]
    learn = _learn(state)
    learn["level"] = level
    kept = {k: v for k, v in learn.get("plan", {}).items() if k not in {m.id for m in inside}}
    learn["plan"] = kept | {m.id: plan[m.id] for m in inside if plan.get(m.id) in ("check", "skip")}
    for m in inside:
        skip = learn["plan"].get(m.id) == "skip"
        for lesson in m.lessons:
            rec = _peek(state, lesson.id)
            if skip and status_of(lesson, state) == "new":
                _rec(state, lesson.id).update(skipped=True, placed=True)
            elif not skip and rec.get("placed"):
                rec.pop("placed", None)
                rec.pop("skipped", None)
    _placement_record(course, learn, part, create=True)["applied"] = st.now().isoformat()
    st.save(state)
    return course_map()


# ----------------------------------------------------------------------------- mixed practice: which technique fits?


def _pattern_items(state: dict) -> list[tuple[ls.Lesson, dict]]:
    """The pattern items the learner has unlocked: those of lessons that are finished, or skipped as known."""
    course = _course(state)
    out = []
    for m in course.modules:
        for b in m.patterns:
            try:
                lesson = course.find(b["lesson"])
            except KeyError:
                continue
            if status_of(lesson, state) in (*FINISHED, "skipped"):
                out.append((lesson, b))
    return out


def patterns_summary(state: dict) -> dict:
    items = _pattern_items(state)
    seen = state.get("learn", {}).get("patterns", {})
    fresh = sum(b["key"] not in seen for _, b in items)
    missed = sum(seen.get(b["key"], {}).get("last_ok") is False for _, b in items)
    ready = len(items) >= PATTERN_MIN and len({lesson.id for lesson, _ in items}) >= 2
    return {"ready": ready, "unlocked": len(items), "new": fresh, "missed": missed, "suggest": ready and fresh + missed >= PATTERN_MIN}


def patterns_start() -> dict:
    """A round of mixed items: missed ones first, then new ones, then the ones not seen for longest; items of the
    same lesson are kept apart, because telling techniques apart is the point."""
    svc.check_no_mock("Pattern practice")
    state = st.load()
    seen = state.get("learn", {}).get("patterns", {})
    items = _pattern_items(state)
    summary = patterns_summary(state)
    if not summary["ready"]:
        return {"items": [], "summary": summary}

    def rank(pair: tuple[ls.Lesson, dict]) -> tuple:
        rec = seen.get(pair[1]["key"])
        if rec is None:
            return (1, "", random.random())
        return (0 if rec.get("last_ok") is False else 2, rec.get("last", ""), random.random())

    picked = sorted(items, key=rank)[:PATTERN_ROUND]
    random.shuffle(picked)
    order: list[tuple[ls.Lesson, dict]] = []
    while picked:  # never the same lesson twice in a row while it can be avoided: take from the fullest lesson
        left = Counter(x[0].id for x in picked)
        free = [x for x in picked if not order or x[0].id != order[-1][0].id] or picked
        nxt = max(free, key=lambda x: left[x[0].id])  # max keeps the first of equals, so ties stay shuffled
        picked.remove(nxt)
        order.append(nxt)
    return {"items": [{"block": public_block(b, state, {}, fresh=True)} for _, b in order], "summary": summary}


def pattern_answer(key: str, payload: dict, lock=None) -> dict:
    """One try. The lesson the item belongs to is only named afterwards: its title would give the answer away."""
    found = next(((lesson, b) for lesson, b in _pattern_items(st.load()) if b["key"] == key), None)
    if found is None:
        raise svc.ServiceError("That item is not available. Start the practice again.")
    lesson, b = found
    correct, extra = _grade(b, payload)
    with lock or contextlib.nullcontext():
        state = st.load()
        rec = _learn(state).setdefault("patterns", {}).setdefault(key, {"seen": 0, "right": 0})
        rec["seen"] += 1
        rec["right"] += bool(correct)
        rec["last"] = st.now().isoformat()
        rec["last_ok"] = bool(correct)
        st.save(state)
    return {"kind": "pattern", "key": key, "correct": bool(correct), "resolved": True, "state": None, **extra,
            **_revealed(b), "lesson": {"id": lesson.id, "title": lesson.title}}


# ----------------------------------------------------------------------------- links between lessons and exercises


def lesson_of_exercise(ex: Exercise) -> dict | None:
    """For an exercise that belongs to a lesson: that lesson and the exercise's role in it."""
    if not ex.is_lesson:
        return None
    for lesson in ls.load_course().lessons:
        for b in lesson.exercises():
            if b["id"] == ex.base_id:
                return {"id": lesson.id, "title": lesson.title, "role": b["role"]}
    return None


def lessons_for_exercise(ex: Exercise, state: dict) -> list[dict]:
    """For a gym exercise: the lessons that prepare it. Those about a language are for the exercise in that language."""
    if ex.is_lesson:
        return []
    course = ls.load_course()
    return [
        {"id": lesson.id, "title": lesson.title, "status": status_of(lesson, state)}
        for m in course.modules
        if m.lang in (None, ex.lang)
        for lesson in m.lessons
        if ex.base_id in lesson.leads_to
    ]
