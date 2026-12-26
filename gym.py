#!/usr/bin/env python3
"""training-gym: your interview workout CLI.

    python gym.py                  overview: progress, what to do next
    python gym.py list [TRACK]     all exercises with status
    python gym.py start ID         read the problem and start the clock
    python gym.py test ID          run the tests on your attempt (records the pass)
    python gym.py hint ID          reveal the next hint
    python gym.py solution ID      show the reference solution
    python gym.py takeaway ID "…"  keep the trick in one line of your own (shown after the next pass)
    python gym.py reset ID         fresh stub for a redo (your attempt is backed up)
    python gym.py next [TRACK]     what to do next
    python gym.py review           spaced repetition: what to redo today
    python gym.py mock             a timed mock round with random problems
    python gym.py progress         progress per track
    python gym.py quiz [TOPIC]     theory flashcards (theory/*.md), e.g. quiz prob, quiz world
    python gym.py cheat [SHEET] [WORDS]  cheat sheets: python, alg, numpy, torch; e.g. cheat np einsum, cheat gather
    python gym.py learn [LESSON]   lessons on data structures and algorithms: the course map, or one lesson
    python gym.py lang [NAME]      work in C++, Rust or Python (data structures and algorithms); --lang for one command
    python gym.py gui              the web GUI: editor, tests, paced hints (opens your browser)

TRACK filters are loose: 'alg', 'numpy', '05', 'wm', 'trees', 'graphs' all work.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from gymlib import state as st
from gymlib.catalog import EXERCISES, TESTS, Exercise, find, gym_catalog, load_catalog, localise, matches_track, track_name
from gymlib import service as svc
from gymlib.langs import LANGS, PYTHON
from gymlib.langs import parse as parse_lang
from gymlib.lessons import PARTS
from gymlib.service import ServiceError, backup_attempt, is_untouched, junit_results, run_pytest, sha, status, write_stub
from gymlib.loader import ROOT
from gymlib.stubs import StubError, make_stub


# ----------------------------------------------------------------------------- output helpers

USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def paint(text: str, *codes: str) -> str:
    return f"\033[{';'.join(codes)}m{text}\033[0m" if USE_COLOR else text


def bold(t: str) -> str:
    return paint(t, "1")


def dim(t: str) -> str:
    return paint(t, "2")


DIFF_COLOR = {"easy": "32", "medium": "33", "hard": "31"}
STATUS_ICON = {"new": "·", "progress": "…", "solved": "✓", "due": "↻", "missing": "?", "broken": "!"}
STATUS_COLOR = {"new": "2", "progress": "33", "solved": "32", "due": "36", "missing": "2", "broken": "31"}


def diff_tag(ex: Exercise) -> str:
    return paint(f"{ex.difficulty:<6}", DIFF_COLOR[ex.difficulty])


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def die(msg: str) -> None:
    print(paint(msg, "31"), file=sys.stderr)
    sys.exit(1)


def get(ex_id: str, lang: str | None = None) -> Exercise:
    """An exercise by id, in the language asked for with --lang, or the one in use (`gym.py lang`)."""
    try:
        ex = find(ex_id, lang or st.lang(st.load()))
        if lang and ex.lang != lang:
            die(f"{ex.base_id} exists only in {' and '.join(LANGS[k].name for k in ex.languages())}: {LANGS[lang].name} is for data structures and algorithms.")
        return ex
    except KeyError:
        close = [e.id for e in load_catalog()[0] if e.id.startswith(ex_id.lower()[:3])][:12]
        die(f"No exercise with id {ex_id!r}." + (f" Did you mean one of: {', '.join(close)}?" if close else ""))
        raise


def selected(track: str | None) -> list[Exercise]:
    """Exercises that match the filter. Without a filter: the practice exercises, not the ones inside lessons."""
    lang = st.lang(st.load())
    exs = [localise(e, lang) for e in (load_catalog()[0] if track else gym_catalog()) if matches_track(e, track)]
    if not exs:
        die(f"No exercises match {track!r}. Try: python gym.py list")
    return exs


# ----------------------------------------------------------------------------- status


def stub_or_die(ex: Exercise) -> str:
    try:
        return svc.stub_text(ex)
    except ServiceError as exc:
        die(str(exc))
        raise


# ----------------------------------------------------------------------------- commands


def cmd_list(args) -> None:
    state = st.load()
    last_track = last_group = None
    exs = selected(args.track)
    width = max(6, *(len(e.id) for e in exs))
    for ex in exs:
        if ex.track != last_track:
            print("\n" + bold(f"{ex.track}  —  {track_name(ex.track)}"))
            last_track, last_group = ex.track, None
        if ex.group and ex.group != last_group:
            print(dim(f"  {ex.group}"))
            last_group = ex.group
        s = status(ex, state)
        icon = paint(STATUS_ICON[s], STATUS_COLOR[s])
        passes = len(state["exercises"].get(ex.id, {}).get("passes", []))
        reps = dim(f" ×{passes}") if passes > 1 else ""
        print(f"   {icon} {ex.id:<{width}} {ex.title:<58} {diff_tag(ex)} {ex.minutes:>3} min{reps}")
    print(dim("\n   · new   … in progress   ✓ solved   ↻ due for review   ? stub not built yet   ! broken exercise"))


def cmd_start(args) -> None:
    ex = get(args.id, args.lang)
    try:
        info = svc.start(ex, fresh=args.fresh)
    except ServiceError as exc:
        die(str(exc))
        raise
    if info["backup"]:
        print(dim(f"Previous attempt saved to {rel(info['backup'])}"))
    if info["already_solved"]:
        print(paint(f"You already solved {ex.id}. For a clean redo: python gym.py start {ex.id} --fresh", "36"))
    when = info["started"]
    clock = f"  Clock already running since {when:%H:%M}." if info["clock"] == "running" else f"  Clock started {when:%H:%M}."

    state = st.load()
    relaxed = svc.first_pass_minutes(ex, state["exercises"].get(ex.id, {}), state)
    target = f"about {ex.minutes} min, untimed" if ex.is_lesson else f"target {ex.minutes} min"
    if relaxed:
        target = f"first pass: {relaxed} min (redos: {ex.minutes} min)"
    print(bold(f"\n{ex.id} · {ex.title}") + f"   {diff_tag(ex)} {target}\n")
    body = ex.docstring().split("\n", 1)[1] if "\n" in ex.docstring() else ""
    print(textwrap.indent(body.strip("\n"), "  "))
    print()
    print(f"  Edit:   {bold(rel(ex.exercise_path))}")
    print(f"  Test:   python gym.py test {ex.id}")
    print(f"  Stuck:  python gym.py hint {ex.id}")
    if ex.is_lesson:
        from gymlib import learning

        owner = learning.lesson_of_exercise(ex)
        back = f" Part of the lesson '{owner['title']}': python gym.py learn {owner['id']}" if owner else ""
        print(dim(f"\n  No clock here: take the time you need.{back}"))
        return
    print(dim(f"\n{clock} Talk through your plan out loud before you type."))


def cmd_test(args) -> None:
    ex = get(args.id, args.lang)
    try:
        svc.stub_text(ex)
        state = st.load()
        if not args.solution and svc.ensure_file(ex, state):  # --solution writes nothing at all
            st.save(state)
        if not args.solution and svc.needs_attempt(ex, state):
            print(paint(f"{ex.id} is still the untouched stub. Open {rel(ex.exercise_path)} and write your solution.", "33"))
            print(dim(f"(Read the problem with: python gym.py start {ex.id})"))
            sys.exit(1)
        extra = ["-v", "--tb=long"] if args.verbose else ["-q", "--tb=short", "--no-header", "-rfE"]
        run = svc.run_tests(ex, "solutions" if args.solution else "exercises", extra=extra, capture=False)
    except ServiceError as exc:
        die(str(exc))
        raise
    if run.compile_error:
        print(run.compile_error)
        die(f"\n{ex.id} {'has a syntax error' if ex.lang == 'python' else 'does not compile yet'}, so no test ran.")
    if run.timed_out:
        die(f"\nThe tests were stopped after {svc.TEST_TIMEOUT_S:.0f} s. Is there an infinite loop?")
    if args.solution:
        sys.exit(run.returncode)
    steps = svc.record_steps(ex, run)
    if steps:
        print(bold("\n  Steps"))
        _print_lab_steps(steps)
    if run.ok:
        print_pass(ex, svc.record_pass(ex))
    elif run.returncode in (0, 5):
        die("No test actually ran (nothing collected, or everything skipped).")
    else:
        print(paint("\nNot yet. Read the first failure carefully: expected vs. got, and which input.", "33"))
        if call := next((c.call for c in run.cases if c.outcome == "fail" and c.call), None):
            print(f"  The call: {call['code'].replace(chr(10), '; ')}")
            print("  " + (f"Stopped with: {call['raised']}" if call["raised"] else f"Left behind: {call['changed']}" if call["changed"] else f"Returned: {call['returned']}"))
            if call["tripped"]:
                print(dim(f"  The test could not go on with that ({call['tripped']})."))
        print(dim(f"More detail: python gym.py test {ex.id} -v    Hint: python gym.py hint {ex.id}"))
    sys.exit(run.returncode)


def print_pass(ex: Exercise, result: dict) -> None:
    if result["already"]:
        print(paint(f"\n✓ {ex.id} still passes (already recorded).", "32"))
        print(dim(f"  For a timed redo from a clean stub: python gym.py start {ex.id} --fresh"))
        return
    entry = result["entry"]
    timing = ""
    if entry["mock"]:
        timing = paint(" after the mock deadline", "33") if entry["late"] else paint(" within the mock deadline", "32")
    elif entry["seconds"] is not None:
        factor = entry.get("target_factor", 1)
        on_time = entry["seconds"] <= ex.minutes * 60 * factor
        goal = f"first-pass target {math.ceil(ex.minutes * factor)}:00, redos {ex.minutes}:00" if factor > 1 else f"target {ex.minutes}:00"
        timing = paint(f" in {st.fmt_duration(entry['seconds'])} ({goal})", "32" if on_time else "33")
    print(paint(f"\n✓ {ex.id} passed{timing}", "32", "1"))
    notes = []
    if entry["hints"]:
        notes.append(f"{entry['hints']} hint(s)")
    if entry["solution_seen"]:
        notes.append("peeked at the solution")
    if ex.is_lesson:
        from gymlib import learning

        owner = learning.lesson_of_exercise(ex)
        if notes:
            print(dim("  used " + ", ".join(notes) + "."))
        if owner:
            print(dim(f"  Back to the lesson: python gym.py learn {owner['id']}"))
        return
    if notes:
        print(dim("  used " + ", ".join(notes) + " — it will come back soon for a clean run."))
    print(dim(f"  Redo scheduled for {result['due']:%a %d %b}. Compare with the reference: python gym.py solution {ex.id}"))
    from gymlib import mine

    line = mine.takeaway(ex, st.load())
    if entry["mock"]:
        return  # locked until the round is over
    if line:
        print(f"  Your takeaway last time: {line['text']}")
    else:
        print(dim(f'  Keep the trick in one line of your own: python gym.py takeaway {ex.base_id} "..."'))


def cmd_takeaway(args) -> None:
    from gymlib import mine

    ex = get(args.id)
    try:
        svc.check_unlocked(ex, st.load(), "Your takeaway")
        line = mine.set_takeaway(ex, " ".join(args.text)) if args.text else mine.takeaway(ex, st.load())
    except ServiceError as exc:
        die(str(exc))
        raise
    print(f"  {ex.base_id} · {ex.title}: {line['text']}" if line else dim(f"  Nothing kept for {ex.base_id} yet."))


def cmd_hint(args) -> None:
    ex = get(args.id, args.lang)
    try:
        revealed, total = svc.reveal_hint(ex)
    except ServiceError as exc:
        die(f"{exc} Try: python gym.py solution {ex.id}")
        raise
    for i, h in enumerate(revealed, 1):
        print(paint(f"Hint {i}/{total}: ", "36") + h)
    if len(revealed) == total:
        print(dim(f"That was the last hint. Still stuck after 10 more minutes? python gym.py solution {ex.id}"))


def cmd_solution(args) -> None:
    ex = get(args.id, args.lang)
    if not args.yes and sys.stdin.isatty():
        ans = input(f"Show the reference solution for {ex.id}? You learn more from 10 more minutes of struggle. [y/N] ")
        if ans.strip().lower() not in {"y", "yes"}:
            return
    try:
        source = svc.view_solution(ex)
    except ServiceError as exc:
        die(str(exc))
        raise
    print(dim(f"{LANGS[ex.lang].comment} {rel(ex.solution_path)}\n"))
    print(source)


def cmd_reset(args) -> None:
    ex = get(args.id, args.lang)
    try:
        saved = svc.reset(ex)
    except ServiceError as exc:
        die(str(exc))
        raise
    if saved:
        print(dim(f"Your previous attempt is saved in {rel(saved)}"))
    print(f"Fresh stub written to {rel(ex.exercise_path)}. Start the clock: python gym.py start {ex.id}")


def pick_next(exs: list[Exercise], state: dict) -> Exercise | None:
    for wanted in (("progress",), ("new", "missing")):
        for ex in exs:
            if status(ex, state) in wanted:
                return ex
    return None


def cmd_next(args) -> None:
    state = st.load()
    if args.track:
        ex = pick_next(selected(args.track), state)
        print(f"Next: {bold(ex.id)} · {ex.title} ({ex.minutes} min)  →  python gym.py start {ex.id}" if ex else "All done here.")
        return
    from gymlib import learning

    catalog = gym_catalog(st.lang(state))
    block = learning.today_block(state)
    if block["next"]:
        lesson = block["next"]
        print(f"Lesson:      {bold(lesson['id'])} · {lesson['title']} ({lesson['minutes']} min)  →  python gym.py learn {lesson['id']}")
    algo = pick_next([e for e in catalog if svc.is_algo(e, st.lang(state))], state)
    ml = pick_next([e for e in catalog if e.track not in svc.ALGO_TRACKS], state)
    if algo:
        print(f"Algorithms:  {bold(algo.id)} · {algo.title} ({algo.minutes} min)  →  python gym.py start {algo.id}")
    if ml:
        print(f"ML coding:   {bold(ml.id)} · {ml.title} ({ml.minutes} min)  →  python gym.py start {ml.id}")
    due = [e for e in catalog if status(e, state) == "due"]
    if due:
        print(f"Reviews due: {len(due)}  →  python gym.py review")
    if block["reviews_due"]:
        print(f"Lesson reviews due: {block['reviews_due']}  →  python gym.py learn --review")


def cmd_review(args) -> None:
    state = st.load()
    from gymlib import learning

    lessons_due = len(learning.reviews_due(state))
    if lessons_due:
        print(f"Lesson questions to revisit: {lessons_due} lesson(s)  →  python gym.py learn --review\n")
    rows = []
    for ex in [v for e in gym_catalog() for v in (e.in_lang(k) for k in LANGS) if v]:  # redos in every language
        rec = state["exercises"].get(ex.id)
        if rec and rec.get("passes"):
            due = st.due_date(rec, ex.minutes)
            if due and due <= st.now() + timedelta(days=args.days):
                rows.append((due, ex, rec))
    if not rows:
        print("Nothing due. Learn something new: python gym.py next")
        return
    rows.sort(key=lambda r: r[0])
    print(bold("Redo from a fresh stub, without hints, within the target time:\n"))
    for due, ex, rec in rows:
        when = "today" if due <= st.now() else f"{due:%a %d %b}"
        print(f"  ↻ {ex.id:<6} {ex.title:<55} ×{len(rec['passes'])}  due {when}")
    print(dim("\n  python gym.py start ID --fresh"))


def print_mock(info: dict) -> None:
    for item in info["items"]:
        mark = paint("✓", "32") if item["passed"] and not item["late"] else paint("✓ late", "33") if item["passed"] else dim("·")
        took = f" in {st.fmt_duration(item['seconds'])}" if item["seconds"] is not None else ""
        print(f"  {mark} {item['id']:<6} {item['title']}{took}")


def cmd_mock(args) -> None:
    if args.end or args.abandon:
        try:
            summary = svc.end_mock(abandon=args.abandon)
        except ServiceError as exc:
            die(str(exc))
            raise
        passed = sum(i["passed"] for i in summary["items"])
        print(bold(f"Mock round {'abandoned' if args.abandon else 'finished'}: {passed}/{len(summary['items'])} passed."))
        print_mock(summary)
        print(dim("  Hints, solutions and pattern guides are unlocked again."))
        return
    current = svc.mock_info()
    if current:
        left = st.fmt_duration(current["remaining_s"]) if not current["over"] else "time is up"
        print(bold(f"A mock round is running ({left}):"))
        print_mock(current)
        print(dim("\n  Check each one with: python gym.py test ID    Finish with: python gym.py mock --end"))
        return
    try:
        result = svc.start_mock(args.track, args.difficulty, args.n, args.minutes, args.lang)
    except ServiceError as exc:
        die(str(exc))
        raise
    info = result["mock"]
    end = datetime.fromisoformat(info["deadline"])
    print(bold(f"Mock round: {len(info['items'])} problem(s), {info['minutes']} minutes, ends at {end:%H:%M}.\n"))
    for item in info["items"]:
        ex = find(item["id"])
        print(f"  {ex.id:<6} {ex.title:<55} {diff_tag(ex)}  {rel(ex.exercise_path)}")
        if ex.id in result["backups"]:
            print(dim(f"         previous attempt saved to {result['backups'][ex.id]}"))
    print(dim("\n  Rules: hints, solutions and pattern guides are locked until you finish the round."))
    print(dim("  Clarify → examples → brute force → optimise → code → test by hand → complexity."))
    print(dim("  Check each one with: python gym.py test ID    Finish with: python gym.py mock --end"))


def cmd_progress(args) -> None:
    state = st.load()
    from gymlib import learning

    by_track: dict[str, list[Exercise]] = defaultdict(list)
    lang = st.lang(state)
    if lang != PYTHON:
        print(f"  Language: {bold(LANGS[lang].name)}" + dim("  (python gym.py lang python switches back)\n"))
    for ex in gym_catalog(lang):
        by_track[ex.track].append(ex)
    total = solved = 0
    print()
    lessons = learning.counts(state)
    if lessons["total"]:
        fill = round(24 * lessons["done"] / lessons["total"])
        bar = paint("█" * fill, "32") + dim("░" * (24 - fill))
        print(f"  {'Lessons (python gym.py learn)':<30} {bar} {lessons['done']:>3}/{lessons['total']:<3}\n")
    for track, exs in by_track.items():
        recs = [state["exercises"].get(e.id, {}) for e in exs]
        done = sum(bool(r.get("passes")) for r in recs)
        due = sum(1 for e, r in zip(exs, recs) if r.get("passes") and st.due_date(r, e.minutes) <= st.now())
        total += len(exs)
        solved += done
        width = 24
        fill = round(width * done / len(exs))
        bar = paint("█" * fill, "32") + dim("░" * (width - fill))
        extra = paint(f"  ↻{due}", "36") if due else ""
        print(f"  {track_name(track):<30} {bar} {done:>3}/{len(exs):<3}{extra}")
    print(f"\n  {bold('Total')}: {solved}/{total} exercises solved")
    days = sorted(
        {datetime.fromisoformat(p["date"]).date() for r in state["exercises"].values() for p in r.get("passes", [])}
    )
    if days:
        streak, day = 0, datetime.now().date()
        if day not in days:
            day -= timedelta(days=1)
        while day in days:
            streak += 1
            day -= timedelta(days=1)
        week = sum(
            1
            for r in state["exercises"].values()
            for p in r.get("passes", [])
            if datetime.fromisoformat(p["date"]) >= st.now() - timedelta(days=7)
        )
        print(f"  Streak: {streak} day(s)   Passes in the last 7 days: {week}")
    print()


def cmd_overview(args) -> None:
    print(bold("\n  training-gym") + dim("  —  reps beat talent when talent doesn't do reps\n"))
    cmd_progress(args)
    cmd_next(argparse.Namespace(track=None))
    print(dim("\n  python gym.py lang | learn | list | start ID | test ID | hint ID | review | mock | --help"))


def cmd_lang(args) -> None:
    try:
        view = svc.set_lang(args.name) if args.name else svc.language_view()
    except ServiceError as exc:
        die(str(exc))
        raise
    print(f"Language: {bold(view['name'])}")
    if view["active"] != PYTHON:
        n = sum(e.lang == view["active"] for e in gym_catalog(view["active"]))
        print(dim(f"  {n} exercises on data structures and algorithms; everything else stays in Python. Passes are kept per language."))
    print(dim("  Change it: python gym.py lang " + "|".join(LANGS) + "    One command only: python gym.py start alg01 --lang rust"))


def cmd_quiz(args) -> None:
    from gymlib.mine import used_languages
    from gymlib.quiz import load_cards

    state = st.load()
    cards = load_cards(args.topic, langs=used_languages(state))
    if args.core:
        cards = [c for c in cards if c.tag == "core"]
    if not cards:
        die(f"No questions found{' for ' + repr(args.topic) if args.topic else ''} in theory/.")
    qstate = state.setdefault("quiz", {})

    if args.list:
        by_file: dict[str, list] = defaultdict(list)
        for c in cards:
            by_file[c.file].append(c)
        print()
        for f, cs in by_file.items():
            seen = [qstate[c.key] for c in cs if c.key in qstate]
            ok = sum(r["last_ok"] for r in seen)
            core = sum(c.tag == "core" for c in cs)
            print(f"  {f:<38} {len(cs):>3} questions ({core} core)   seen {len(seen):>3}   last answer right {ok:>3}")
        print(dim("\n  python gym.py quiz <topic> [--n 10] [--core]"))
        return

    picks = svc.quiz_pick(args.topic, args.core, args.n)
    interactive = sys.stdin.isatty()
    asked = right = 0
    for i, c in enumerate(picks, 1):
        print(bold(f"\n[{i}/{len(picks)}] {c.text}") + dim(f"   ({c.file} · {c.tag})"))
        if c.body:
            print("\n" + textwrap.indent(c.body, "    "))
        if interactive:
            input(dim("  Answer out loud first, then press Enter... "))
        print(textwrap.indent(c.answer, "    "))
        if not interactive:
            continue
        ans = input(paint("\n  Did you get it? [y]es / [n]o / [q]uit: ", "36")).strip().lower()
        if ans.startswith("q"):
            break
        ok = ans.startswith("y")
        svc.quiz_answer(c.key, ok)
        asked += 1
        right += ok
    if interactive and asked:
        print(bold(f"\n  {right}/{asked} right.") + dim(" Missed questions come back first next time."))


def cmd_cheat(args) -> None:
    from gymlib import cheatsheets as cs

    try:
        svc.check_no_mock("The cheat sheet")
    except ServiceError as exc:
        die(str(exc))
    sheets = cs.load_sheets()
    if not sheets:
        die(f"No cheat sheets found in {rel(cs.SHEETS_DIR)}/.")
    words = list(args.words)
    key = cs.resolve(words[0]) if words else None
    if key:
        words = words[1:]
    chosen = [s for s in sheets if s.key == key] if key else sheets

    if not words and not key:
        print()
        for s in sheets:
            print(bold(f"  {s.key:<11}") + dim(f" {rel(s.path)}"))
            print(textwrap.fill(" · ".join(s.sections), width=110, initial_indent="    ", subsequent_indent="    "))
        print(dim("\n  python gym.py cheat numpy            the whole sheet"))
        print(dim("  python gym.py cheat numpy einsum     only the parts that mention einsum"))
        print(dim("  python gym.py cheat gather scatter   search every sheet (all words must match)"))
        return

    query = " ".join(words)
    total = 0
    lang = st.lang(st.load())  # the algorithm templates exist in every language of the gym
    for s in chosen:
        text = s.in_language(lang)
        found, count = cs.search(text, query) if query else (cs.sections(text), 1)
        if not count:
            continue
        total += count
        print(paint(f"\n━━ {s.title} ", "1", "36") + dim(rel(s.path)))
        for title, blocks in found:
            if title:
                print(bold(f"\n## {title}"))
            for b in blocks:
                print()
                print(_render_block(b))
    if query and not total:
        die(f"Nothing matches {query!r}" + (f" in the {chosen[0].title} sheet." if key else "."))


def _render_block(block: str) -> str:
    """Markdown block for the terminal: code without its fences, indented and coloured; inline code coloured too."""
    if block.startswith("```"):
        lang = block.splitlines()[0][3:].strip()
        code = "\n".join(block.splitlines()[1:-1])
        return textwrap.indent(_color_python(code) if lang in ("", "python", "py") else code, "    ")
    text = block.replace("\\|", "|")
    return re.sub(r"`([^`]+)`", lambda m: _color_python(m[1]), text) if USE_COLOR else text


def _color_python(code: str) -> str:
    """ANSI colours for a Python snippet, from the stdlib tokenizer; plain text if it does not tokenize."""
    import builtins
    import io
    import keyword
    import tokenize

    if not USE_COLOR:
        return code
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, SyntaxError):
        return code
    starts = [0]
    for line in code.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    offset = lambda rc: starts[rc[0] - 1] + rc[1] if rc[0] - 1 < len(starts) else len(code)
    strings = {tokenize.STRING} | {getattr(tokenize, n) for n in ("FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END") if hasattr(tokenize, n)}
    out, prev, after_def = [], 0, False
    for i, tok in enumerate(tokens):
        start, end = offset(tok.start), offset(tok.end)
        if end <= start:
            continue
        text, color = code[start:end], None
        nxt = tokens[i + 1].string if i + 1 < len(tokens) else ""
        if tok.type == tokenize.COMMENT and text.startswith("# ->"):  # "# -> value  note": the value stands out
            value, _, note = text.partition("  ")
            out.append(code[prev:start] + paint(value, "1", "32") + (paint("  " + note, "90") if note else ""))
            prev = end
            continue
        if tok.type == tokenize.COMMENT:
            color = ("90",)
        elif tok.type in strings:
            color = ("33",)
        elif tok.type == tokenize.NUMBER or text in ("True", "False", "None"):
            color = ("36",)
        elif tok.type == tokenize.NAME:
            soft = (keyword.issoftkeyword(text) and text != "_" and tok.line.lstrip().startswith(text + " ")
                    and nxt not in ("=", ".", ",", ")", ":", "("))  # `match = 3` is a name, `match x:` a keyword
            if after_def or (i and tokens[i - 1].string == "@"):
                color = ("1", "34")
            elif keyword.iskeyword(text) or soft:
                color = ("35",)
            elif nxt == "(" or hasattr(builtins, text):
                color = ("34",)
            after_def = text in ("def", "class")
        out.append(code[prev:start] + (paint(text, *color) if color else text))
        prev = end
    return "".join(out) + code[prev:]


# ----------------------------------------------------------------------------- maintenance


def cmd_build(args) -> None:
    """Create missing stubs; refresh stubs you never touched; --force also replaces edited files (backed up)."""
    state = st.load()
    created = rewritten = broken = 0
    for ex in load_catalog()[0]:
        try:
            stub = ex.stub()
        except (StubError, ValueError) as exc:
            print(paint(f"  skip {ex.id}: {exc}", "31"))
            broken += 1
            continue
        path = ex.exercise_path
        if not path.exists():
            write_stub(ex, state)
            created += 1
            continue
        text = path.read_text()
        if text == stub:
            state.setdefault("stubs", {})[ex.id] = sha(stub)
            continue
        untouched = sha(text) == state.get("stubs", {}).get(ex.id)
        if not (untouched or args.force):
            continue
        saved = None if untouched else backup_attempt(ex, state)
        write_stub(ex, state)
        rewritten += 1
        if saved:
            print(dim(f"  backed up {ex.id} to {rel(saved)}"))
    st.save(state)
    print(f"Stubs: {created} created, {rewritten} regenerated" + (f", {broken} broken" if broken else "") + ".")
    if broken:
        sys.exit(1)


def cmd_selfcheck(args) -> None:
    """Maintainers: every solution passes its tests, every fresh stub imports and fails them."""
    if args.lang and args.lang != PYTHON:
        from gymlib.bridge import selfcheck

        sys.exit(selfcheck.run(args.lang, args.tracks, paint))
    catalog, parse_problems = load_catalog()
    filters = args.tracks
    problems = [p for p in parse_problems if not filters or any(f in p for f in filters)]
    warnings: list[str] = []
    exs = [e for e in catalog if not filters or any(matches_track(e, f) for f in filters)]
    from gymlib import lessons as ls

    print(bold("Checking the lessons in learn/ ..."), flush=True)
    lesson_problems, lesson_warnings = ls.validate(filters)
    problems += lesson_problems
    warnings += lesson_warnings
    n_lessons = sum(ls._selected(x, filters) for x in ls.load_course().lessons)
    if filters and not exs and not n_lessons:
        problems.append(f"no exercise or lesson matches {' '.join(filters)}")

    known_tests = {e.test_path for e in catalog}
    for t in sorted(TESTS.rglob("test_*.py")):
        if t not in known_tests and (not filters or any(f in str(t.relative_to(TESTS)) for f in filters)):
            problems.append(f"orphan test file without a solution: {t.relative_to(ROOT)}")

    tmp = Path(tempfile.mkdtemp(prefix="gym-selfcheck-"))
    try:
        stub_root = tmp / "stubs"
        runnable = []
        for ex in exs:
            if not ex.test_path.exists():
                problems.append(f"{ex.id}: missing test file {ex.test_path.relative_to(ROOT)}")
                continue
            try:
                stub = ex.stub()
                hints = ex.hints()
            except (StubError, ValueError, SyntaxError) as exc:
                problems.append(f"{ex.id}: {exc}")
                continue
            if not hints:
                warnings.append(f"{ex.id}: no HINTS")
            dest = stub_root / ex.relpath
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(stub)
            if not ex.exercise_path.exists():
                warnings.append(f"{ex.id}: exercises/ stub missing (run: python gym.py build)")
            elif ex.exercise_path.read_text() != stub:
                warnings.append(f"{ex.id}: exercises/ file differs from a fresh stub (edited, or stale)")
            runnable.append(ex)

        if runnable:
            # A stub that cannot even be imported (e.g. uses a name defined only in a HIDE block) is broken.
            check = subprocess.run(
                [sys.executable, "-m", "gymlib.importcheck", *(str(stub_root / e.relpath) for e in runnable)],
                cwd=ROOT, capture_output=True, text=True,
            )
            by_path = {str(stub_root / e.relpath): e for e in runnable}
            for line in check.stdout.splitlines():
                path, _, err = line.partition("\t")
                if path in by_path:
                    problems.append(f"{by_path[path].id}: the fresh stub does not import: {err}")

            paths = [e.test_path for e in runnable]
            common = ["--no-header", "--continue-on-collection-errors"]
            print(bold(f"Running {len(paths)} test files against solutions/ ..."), flush=True)
            run_pytest(paths, "solutions", ["-q", "--tb=short", "--durations=8", *common], junit=tmp / "solutions.xml")
            print(bold(f"Running {len(paths)} test files against fresh stubs ..."), flush=True)
            run_pytest(paths, str(stub_root), ["-q", "--tb=no", *common], junit=tmp / "stubs.xml", capture=True)
            sol, stub_res = junit_results(tmp / "solutions.xml"), junit_results(tmp / "stubs.xml")
            for ex in runnable:
                s_cases = sol.get(ex.id, [])
                if not s_cases:
                    problems.append(f"{ex.id}: no tests collected (or collection error)")
                    continue
                bad = [n for n, r in s_cases if r == "fail"]
                if bad:
                    problems.append(f"{ex.id}: solution FAILS {len(bad)} test(s): {', '.join(bad[:4])}")
                skipped = [n for n, r in s_cases if r == "skip"]
                if skipped:
                    problems.append(f"{ex.id}: skipped test(s) prove nothing: {', '.join(skipped[:4])}")
                st_cases = stub_res.get(ex.id, [])
                if not st_cases:
                    problems.append(f"{ex.id}: no results for the fresh stub (collection error?)")
                    continue
                passing_on_stub = [n for n, r in st_cases if r == "pass"]
                if ex.track == "08_debugging":
                    if not any(r == "fail" for _, r in st_cases):
                        problems.append(f"{ex.id}: every test passes on the buggy stub — the bugs are not caught")
                elif passing_on_stub:
                    problems.append(f"{ex.id}: test(s) pass on the empty stub: {', '.join(passing_on_stub[:4])}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    for w in warnings:
        print(paint("  warn  ", "33") + w)
    for p in problems:
        print(paint("  FAIL  ", "31") + p)
    print(bold(f"\nselfcheck: {len(exs)} exercises, {n_lessons} lessons, {len(problems)} problem(s), {len(warnings)} warning(s)."))
    sys.exit(1 if problems else 0)


# ----------------------------------------------------------------------------- lessons (python gym.py learn)

LESSON_ICON = {"new": "·", "learning": "…", "done": "✓", "tested_out": "✓", "skipped": "–"}
LESSON_COLOR = {"new": "2", "learning": "33", "done": "32", "tested_out": "32", "skipped": "2"}


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def _inline(text: str) -> str:
    """A step note for the terminal: `code` spans in bold instead of backticks."""
    return re.sub(r"`([^`]+)`", lambda m: bold(m.group(1)), text)


def _print_md(text: str, indent: str = "  ") -> None:
    """Lesson prose for the terminal: headings in bold, code blocks coloured, the rest as written."""
    code: list[str] | None = None
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            if code is not None:
                print(textwrap.indent(_color_python("\n".join(code)), indent + "    "))
                code = None
            else:
                code = []
        elif code is not None:
            code.append(line)
        elif line.startswith("#"):
            print("\n" + indent + bold(line.lstrip("#").strip()))
        else:
            print(indent + (re.sub(r"`([^`]+)`", lambda m: _color_python(m[1]), line) if USE_COLOR else line))


def _read_lines(prompt: str) -> str:
    """Several lines from the keyboard, ended by an empty line."""
    print(dim(prompt))
    lines: list[str] = []
    while True:
        line = input("  > ")
        if not line.strip() and (lines or not line):
            break
        lines.append(line)
    return "\n".join(lines)


def _ask(lesson_id: str | None, b: dict, review: bool = False, sender=None, unknown: bool = False) -> bool:
    """Ask one question block in the terminal until it is resolved; True if the first answer was right.
    `sender` replaces the lesson's own answer route (placement check, pattern practice); with `unknown`, a '?'
    means "I do not know yet"."""
    from gymlib import learning

    def send(**payload) -> dict:
        if sender:
            return sender(payload)
        return learning.answer(lesson_id, b["key"], {**payload, "review": review})

    kind = b["kind"]
    _print_md(b["prompt"])
    if kind in ("predict",):
        print(textwrap.indent(_color_python(b["code"]), "      "))
    first: bool | None = None
    tries = 0
    while True:
        tries += 1
        if kind == "predict":
            text = _read_lines("  What does it print? Finish with an empty line ('?' " + ("if you do not know yet)." if unknown else "gives up)."))
            if not text.strip():
                tries -= 1
                continue
            r = send(**({"dont_know": True} if unknown else {"reveal": True})) if text.strip() == "?" else send(answer=text)
        elif kind in ("quiz", "pattern"):
            for i, option in enumerate(b["options"]):
                print(f"    {chr(97 + i)}) {option}")
            pick = input("  Your choice" + (" ('?' if you do not know yet): " if unknown else ": ")).strip().lower()[:1]
            if unknown and pick == "?":
                r = send(dont_know=True)
            elif not pick or not 0 <= ord(pick) - 97 < len(b["options"]):
                tries -= 1
                continue
            else:
                r = send(choice=ord(pick) - 97)
                print(dim("  " + r.get("feedback_for_choice", "")))
        elif kind == "arrange":
            for n, line in enumerate(b["lines"], start=1):
                print(f"    {n:>2}  " + _color_python(line["text"]))
            text = input("  The order, e.g. 3 1 2 ('?' gives up): ").replace(",", " ").split()
            if text == ["?"]:
                r = send(reveal=True)
            else:
                try:
                    r = send(order=[b["lines"][int(t) - 1]["i"] for t in text])
                except (ValueError, IndexError, ServiceError):
                    print(dim(f"  Type each number from 1 to {len(b['lines'])} once."))
                    tries -= 1
                    continue
                if not r["correct"] and (r.get("error") or r.get("output")):
                    print(dim(textwrap.indent((r.get("output") or "") + (r.get("error") or ""), "    ")))
        else:  # explain
            input(dim("  Say or type your answer, then press Enter to compare: "))
            _print_md(learning.answer(lesson_id, b["key"], {"reveal": True})["model"], "    ")
            r = send(self_ok=input("  Did yours make the same point? [y/n] ").strip().lower().startswith("y"))
        if first is None:
            first = bool(r["correct"])
        if r["resolved"]:
            if kind == "explain":
                print(dim("  Noted.\n"))
                return bool(first)
            print(paint("  ✓ Right." if r["correct"] else "  Here is the answer.", "32" if r["correct"] else "33"))
            if kind == "predict" and not r["correct"]:
                print(textwrap.indent(r.get("expected", ""), "      "))
            right = r.get("answer_index")
            if kind in ("quiz", "pattern") and not r["correct"] and right is not None:
                print(f"    {chr(97 + right)}) {b['options'][right]}")
                print(dim(f"    {r['feedback'][right]}"))
            if kind == "arrange" and not r["correct"]:
                print(textwrap.indent(_color_python("\n".join(r.get("solution", []))), "      "))
            if r.get("explain"):
                _print_md(r["explain"], "    ")
            print()
            return bool(first)
        print(paint("  Not yet." + (f" {r['hint']}" if r.get("hint") else ""), "33"))


def _print_program(code: str, indent: str = "    ") -> None:
    for n, line in enumerate(code.split("\n"), start=1):
        print(f"{indent}{dim(f'{n:>2}')}  {_color_python(line) if line.strip() else ''}")


def _print_steps(lesson_id: str) -> None:
    """For authors: every '::: trace' and '::: hand' block of a lesson as text, with the answers. Reads only;
    writes no progress."""
    from gymlib import learning, tracer

    lesson = learning.get_lesson(lesson_id.lower())
    blocks = [b for b in lesson.blocks if b["kind"] == "trace"]
    hands = [b for b in lesson.blocks if b["kind"] == "hand"]
    if not blocks and not hands:
        print(f"{lesson.id} has no '::: trace' or '::: hand' block.")
        return
    for n, b in enumerate(hands, start=1):
        try:
            moves = learning.hand_moves(lesson.id, b["key"])
        except ServiceError as exc:
            print(paint(f"\n  By hand {n} of {len(hands)}: {exc}", "31"))
            continue
        print(bold(f"\n  By hand {n} of {len(hands)}") + dim(f"   {len(moves) - 1} move(s); drawn: {', '.join(b['options']['show'])}"))
        for k, move in enumerate(moves, start=1):
            for line in move["text"]:
                print("       " + line.replace("\n", "\n       "))  # a grid takes a line per row
            if move["verb"]:
                print(paint(f"  {k:>3}  line {move['line']}: {move['verb']} {' , '.join(move['names'])}", "36"))
            else:
                print(dim("       (nothing is left to do)"))
    for n, b in enumerate(blocks, start=1):
        t = tracer.trace_snippet(b["code"])
        asks = sum("ask" in step for step in t["steps"])
        print(bold(f"\n  Trace {n} of {len(blocks)}") + dim(f"   {len(t['steps'])} steps, stops for {asks} question(s)"))
        if b["options"]["calls"] and t["ok"]:
            made = tracer.call_tree(t["steps"], b["options"]["calls"])
            print(dim(f"  calls drawn: {len(made)}  ({', '.join(c['name'] + '(' + c['args'] + ')' for c in made[:8])}{', …' if len(made) > 8 else ''})"))
        options = " ".join(f"{k}={v}" for k, v in b["options"].items() if v)
        if options:
            print(dim(f"  options: {options}"))
        print(dim(f"  positions read off the code: {tracer.pointer_map(b['code']) or 'none'}"))
        _print_program(tracer.display_code(b["code"]))
        if t["timed_out"] or t["truncated"] or not t["ok"]:
            print(paint("  This program cannot be stepped through: " + (t["error"].strip() or "it runs for too long"), "31"))
            continue
        io = tracer.table_io(t["steps"], b["code"], b["options"]["table"])
        arrays = tracer.array_names(t["steps"])
        cell = lambda c: c[0] + (f"[{', '.join(map(str, c[1:]))}]" if c[0] in arrays else "".join(f"[{i}]" for i in c[1:]))  # noqa: E731
        for k, step in enumerate(t["steps"]):
            print(f"  {k + 1:>3}  {step['note']}")
            if io[k]:  # table=: what the page marks in the table before the next line runs
                reads, writes = (", ".join(cell(c) for c in io[k][key]) for key in ("reads", "writes"))
                print(dim("       next line" + (f" reads {reads}" if reads else "") + (" and" if reads and writes else "") + (f" writes {writes}" if writes else "")))
            ask = step.get("ask")
            if ask:
                answer = ask.get("text", ask.get("error"))
                print(paint(f"       ? line {step['line']} runs next. What will `{ask['expr']}` be after it?  ->  {answer}", "36"))


def cmd_learn(args) -> None:
    from gymlib import learning

    try:
        if args.steps:
            if not args.lesson:
                die("Name a lesson: python gym.py learn hash1 --steps")
            return _print_steps(args.lesson)
        if args.level or args.knows:
            view = learning.set_level(args.level, args.knows)
            if args.level:
                print(f"Level set to: {learning.LEVEL_INFO[args.level][0]}")
            if args.knows:
                print(f"Noted: {next(x['label'] for x in view['knows']['options'] if x['id'] == args.knows)}")
        if args.plan or args.hours is not None or args.weeks is not None:
            return _learn_plan(args)
        if args.review:
            return _learn_review()
        if args.placement:
            return _learn_placement(args.part[0] if args.part else None)
        if args.patterns:
            return _learn_patterns()
        if args.lesson:
            return _learn_lesson(args.lesson, "lesson" if args.full else None)
        course = learning.course_map()
    except ServiceError as exc:
        die(str(exc))
        raise
    if not course["modules"]:
        print("There are no lessons yet (learn/ is empty).")
        return
    print()
    heading = None
    for module in course["modules"]:
        if len(course["parts"]) > 1 and module["part"] != heading:
            heading = module["part"]
            part = next(p for p in course["parts"] if p["id"] == heading)
            print(bold(f"  {part['title'].upper()}") + dim(f"  {part['done']}/{part['total']}") + "\n")
        optional = dim(f"  ({module['optional']})") if module["optional"] else ""
        if module.get("plan"):
            optional += dim(f"  ({'check first' if module['plan'] == 'check' else 'skipped by your plan'})")
        print(bold(f"  {module['title']}") + dim(f"  {module['done']}/{module['total']}") + optional)
        for x in module["lessons"]:
            icon = paint(LESSON_ICON[x["status"]], LESSON_COLOR[x["status"]])
            note = "tested out" if x["status"] == "tested_out" else "skipped" if x["status"] == "skipped" else ""
            note = "review due" if x["review_due"] else note
            deep = (dim(" [lab]") if x.get("kind") == "lab" else "") + (dim(" [deep]") if x["tier"] == "deep" else "")
            print(f"   {icon} {x['id']:<7} {x['title']:<52} {x['minutes']:>3} min{deep}  {dim(note)}")
        print()
    if course["level"] is None:
        print(dim("  Pick where you start: python gym.py learn --level new | standard | refresh"))
    if course["level"] is not None and course["knows"]["value"] is None:
        print(dim(f"  New to {course['knows']['name']}, or used to it? python gym.py learn --knows new | used"))
    for n, part in enumerate(course["parts"]):
        if part["placement"]["questions"] and not part["placement"]["taken"]:
            print(dim(f"  Not sure where to start{' with ' + part['title'] if n else ''}? python gym.py learn --placement{' --part ' + part['id'] if n else ''}"))
    if course["next"]:
        print(f"  Next: {bold(course['next']['id'])} · {course['next']['title']}  →  python gym.py learn {course['next']['id']}")
    for part in course["parts"]:
        if part["next"] and part["next"]["id"] != course["next"]["id"]:
            print(dim(f"  Next in {part['title']}: {part['next']['id']} · {part['next']['title']}"))
    if course["reviews_due"]:
        print(f"  Lesson reviews due: {course['reviews_due']}  →  python gym.py learn --review")
    if course["patterns"]["suggest"]:
        waiting = course["patterns"]["new"] + course["patterns"]["missed"]
        print(f"  Mixed practice, which technique fits? {waiting} problem(s) waiting  →  python gym.py learn --patterns")
    plan = course["planner"]
    if plan["set"] and not plan["finished"]:
        state = "on track" if plan["fits"] else f"needs {plan['needed_hours']:g} h a week to finish in time"
        print(f"  Your plan: week {plan['week']} of {plan['weeks']}, {state}  →  python gym.py learn --plan")
    elif not plan["set"] and plan["lessons"]["core"]:
        print(dim("  Fit the lessons to your weeks: python gym.py learn --plan --hours 5 --weeks 8"))
    print(dim("  The web GUI shows the same lessons with an editor: python gym.py gui"))


def _hm(minutes: float) -> str:
    """Minutes as `3 h 20` or `45 min`."""
    hours, rest = divmod(int(round(minutes)), 60)
    return f"{rest} min" if not hours else f"{hours} h" + (f" {rest:02d}" if rest else "")


def _learn_plan(args) -> None:
    """`learn --plan`: show the plan; with --hours and --weeks set it first; `--plan off` removes it."""
    from gymlib import learning

    if args.plan == "off":
        learning.plan_clear()
        print("Plan removed. Your progress is untouched.")
        return
    if (args.hours is None) != (args.weeks is None):
        die("A plan needs both: python gym.py learn --plan --hours 5 --weeks 8")
    v = learning.plan_set(args.hours, args.weeks, args.deep, args.part) if args.hours is not None else learning.plan_view()
    left = v["minutes"]
    print()
    if not v["set"]:
        print(bold("  No plan yet."))
        print(f"  Left to do: {v['lessons']['core']} core lessons, about {_hm(left['core'])}" + (f"; {v['lessons']['deep']} that go deeper, about {_hm(left['deep'])}" if left["deep"] else "") + ".")
        for pace in v["paces"]:
            more = f" ({pace['all']} with the deeper ones)" if pace["all"] != pace["core"] else ""
            print(dim(f"    at {pace['hours']:>2} h a week: {pace['core']} week(s){more}"))
        if len(v["parts"]) > 1:
            print(dim("    by part: " + "; ".join(f"{p['title']} {_hm(p['minutes']['core'])} (--part {p['id']})" for p in v["parts"])))
        print("  Set one: python gym.py learn --plan --hours 5 --weeks 8   (add --deep to include the lessons that go deeper)")
        return
    what = "all lessons" if v["deep"] else "the core lessons"
    chosen = [p["title"] for p in v["parts"] if p["chosen"]]
    what += f" of {' and '.join(chosen)}" if len(chosen) < len(v["parts"]) else ""
    print(bold(f"  Your plan: {v['hours']:g} h a week for {v['weeks']} weeks, {what}") + dim(f"  (set {v['start'][:10]}, ends {v['end'][:10]})"))
    if v["finished"]:
        print(paint("  Everything in the plan is done.", "32"))
    elif v["fits"]:
        print(paint(f"  On track: what is left fits the {v['weeks_left']} week(s) you have.", "32"))
    else:
        late = "The weeks of the plan are over" if v["over"] else f"What is left does not fit the {v['weeks_left']} week(s) you have"
        print(paint(f"  {late}: at this pace it takes {v['weeks_needed']} more week(s).", "33"))
        print(f"  To finish in time: {v['needed_hours']:g} h a week" + (", or leave the deeper lessons for later (set the plan again without --deep)." if v["deep"] and v["core_fits"] else "."))
    print(dim(f"  Of every week, {round(v['review_share'] * 100)}% is kept for reviews: {_hm(v['per_week'])} for new lessons. Times follow your level ({v['level']})."))
    if v["done_this_week"]:
        print(dim(f"  Done this week already: {', '.join(x['id'] for x in v['done_this_week'])} ({_hm(v['spent'])})."))
    print()
    for week in v["schedule"]:
        if not week["lessons"]:
            continue
        tag = "  ← this week" if week["now"] else "  (after the plan ends)" if week["late"] else ""
        print(bold(f"  Week {week['n']}") + dim(f"  from {week['from'][:10]} · {_hm(week['minutes'])}") + paint(tag, "33" if week["late"] else "36"))
        for x in week["lessons"]:
            extra = (dim(" [lab]") if x["kind"] == "lab" else "") + (dim(" [deep]") if x["tier"] == "deep" else "") + (dim(" in progress") if x["status"] == "learning" else "")
            print(f"    {x['id']:<7} {x['title']:<52} {x['planned']:>3} min{extra}")
    if v["left_out"]:
        print(dim(f"\n  Left out, they go deeper: {', '.join(x['id'] for x in v['left_out'])}. Include them with --deep."))
    print(dim("\n  Change it: python gym.py learn --plan --hours H --weeks W   ·   remove it: python gym.py learn --plan off"))


def _learn_lesson(lesson_id: str, mode: str | None) -> None:
    from gymlib import learning

    view = learning.open_lesson(lesson_id.lower(), mode)
    interactive = sys.stdin.isatty()
    print(bold(f"\n  {view['title']}") + dim(f"   {view['module_title']} · about {view['minutes']} min · {view['path']}"))
    if view["mode"] == "check":
        print(dim("  Check first: the questions and the exercise only. The full lesson: python gym.py learn "
                  f"{view['id']} --full"))
    missing = [r for r in view["requires"] if r["status"] not in learning.FINISHED]
    if missing:
        print(dim("  Builds on: " + ", ".join(f"{r['title']} ({r['id']})" for r in missing)))
    print()
    for b in view["blocks"]:
        kind = b["kind"]
        if kind == "md":
            _print_md(b["text"])
            print()
        elif kind == "note":
            print(paint(f"  {b['title']}", "36"))
            _print_md(b["text"], "    ")
            print()
        elif kind == "run":
            print(textwrap.indent(_color_python(b["code"]) if b.get("lang", "python") == "python" else b["code"], "      "))
            result = learning.run_code(b["code"], b.get("lang", "python"))
            print(dim(textwrap.indent((result["stdout"] + result["error"]).rstrip("\n"), "      → ")) + "\n")
        elif kind == "exercise":
            done = paint("✓ passed", "32") if b["passed"] else "to do"
            label = {"complete": "Complete the missing lines", "build": "Build it, step by step"}.get(b["role"], "Write it yourself")
            print(bold(f"  {label}: {b['id']} · {b['title']}") + f"   {done}")
            if b["text"]:
                _print_md(b["text"], "    ")
            _print_lab_steps(b.get("steps") or [])
            print(dim(f"    python gym.py start {b['id']}   then   python gym.py test {b['id']}\n"))
        elif kind == "trace":
            try:
                _step_through(view["id"], b, interactive)
            except (EOFError, KeyboardInterrupt):
                print(dim("\n  Stopped here; your answers so far are saved."))
                return
        elif b["state"] and b["state"]["ok"]:
            print(dim(f"  ✓ answered: {b['prompt'].splitlines()[0][:90]}\n"))
        elif kind == "hand" and interactive:
            try:
                _by_hand(view["id"], b)
            except (EOFError, KeyboardInterrupt):
                print(dim("\n  Stopped here; your answers so far are saved."))
                return
        elif interactive:
            try:
                _ask(view["id"], b)
            except (EOFError, KeyboardInterrupt):
                print(dim("\n  Stopped here; your answers so far are saved."))
                return
        else:
            _print_md(b["prompt"])
            if kind == "predict":
                print(textwrap.indent(b["code"], "      "))
            print()
    after = learning.lesson_summary(learning.get_lesson(view["id"]), st.load())
    q, e = after["progress"]["questions"], after["progress"]["exercises"]
    if after["status"] in learning.FINISHED:
        print(paint(f"  ✓ Lesson done{' (tested out)' if after['status'] == 'tested_out' else ''}.", "32", "1"))
        for link in view["leads_to"]:
            print(dim(f"    Now try it in the gym: python gym.py start {link['id']}   ({link['title']})"))
    else:
        print(dim(f"  Questions {q['done']}/{q['total']} · exercises {e['done']}/{e['total']}. "
                  "The lesson is done when both are complete."))


def _print_lab_steps(steps: list[dict]) -> None:
    """The steps of a build-it lab with what the last test run said about each."""
    for x in steps:
        mark = paint("✓", "32") if x["outcome"] == "pass" else paint("✗", "31") if x["outcome"] == "fail" else dim("○")
        print(f"    {mark} {x['n']}. {_inline(x['title'])}")


def _by_hand(lesson_id: str, b: dict) -> None:
    """A '::: hand' block in the terminal: the structure in words, and one typed move at a time."""
    from gymlib import learning

    verb = b["verb"]
    how = {
        "pick": "Type what comes next: a node by the value it shows, a cell as h[2].",
        "swap": "Type the two that swap places, for example: h[0] h[2]",
        "link": "Type the node whose arrow changes and where it must point, for example: 3 None",
    }[verb]
    print(paint("  By hand", "36") + dim("   you make the moves; every move is checked"))
    _print_md(b["prompt"], "    ")
    print(dim(f"    {how} 'done' when nothing is left to do, '?' shows the move."))
    view = learning.hand_start(lesson_id, b["key"])["view"]
    while True:
        for line in view["text"]:
            print("      " + line.replace("\n", "\n      "))  # a grid takes a line per row
        text = input("    > ").strip()
        if not text:
            continue
        try:
            if text.lower() == "done":
                payload = {"done": True}
            elif text == "?":
                payload = {"reveal": True}
            else:
                payload = {"targets": learning.hand_targets(view, verb, text)}
            r = learning.hand_move(lesson_id, b["key"], view["n"], payload)
        except ServiceError as exc:
            print(dim(f"    {exc}"))
            continue
        if r.get("finished"):
            note = "every move was right" if not r["misses"] else f"with {plural(r['misses'], 'wrong move')}"
            print(paint(f"    ✓ Done, {note}.", "32"))
            if r["explain"]:
                _print_md(r["explain"], "    ")
            print()
            return
        if "view" in r:
            names = " and ".join(learning.hand_names(view, r["move"]))
            print(paint(f"    ✓ Right: {names}." if r["correct"] else f"    The move was: {names}.", "32" if r["correct"] else "33"))
            view = r["view"]
        else:
            print(paint(f"    ✗ {r['message']}", "33"))


def _step_through(lesson_id: str, b: dict, interactive: bool) -> None:
    """A '::: trace' block in the terminal: the program, then one sentence per step. Where the lesson asks for a
    prediction it waits for one (in a terminal); nothing here is graded or saved."""
    from gymlib import learning

    t = learning.trace_steps(lesson_id, b["key"])
    stops = sum("ask" in step for step in t["steps"])
    print(paint("  Step through", "36") + dim(f"   {len(t['steps'])} steps" + (f", it stops {plural(stops, 'time')} for a prediction" if stops else "")))
    if b["prompt"]:
        _print_md(b["prompt"], "    ")
    _print_program(b["code"])
    if interactive:
        input(dim("    Read the program, then press Enter to run it one step at a time. "))
    right = asked = 0
    for k, step in enumerate(t["steps"]):
        print(f"    {dim(f'{k + 1:>3}')}  {_inline(step['note'])}")
        if "ask" not in step:
            continue
        expr = step["ask"]["expr"]
        if not interactive:
            print(paint(f"         ? Line {step['line']} runs next: what will {expr} be after it? The next step says.", "36"))
            continue
        guess = input(paint(f"         ? Line {step['line']} runs next. What will {expr} be after it? ('?' shows it) ", "36")).strip()
        r = learning.trace_check(lesson_id, b["key"], k, guess, reveal=guess in ("", "?"))
        if guess in ("", "?"):
            print(dim(f"           {r['expr']} becomes {r['text']}"))
        else:
            asked += 1
            right += r["correct"]
            print(paint(f"           {'✓ Right' if r['correct'] else '✗ Not this time'}: {r['expr']} becomes {r['text']}", "32" if r["correct"] else "33"))
    if asked:
        print(dim(f"    You predicted {right} of {asked} correctly."))
    if b["explain"]:
        _print_md(b["explain"], "    ")
    print()


def _learn_placement(part: str | None = None) -> None:
    from gymlib import learning

    view = learning.placement_view(part=part)
    total = sum(m["total"] for m in view["modules"])
    if not total:
        print("There are no placement questions yet.")
        return
    if not sys.stdin.isatty():
        print(f"The placement check asks {total} short questions. Run it in a terminal, or use the GUI.")
        return
    print(bold(f"\n  Placement check: {total} short questions, two or three per module. One try each."))
    print(dim("  '?' means \"I do not know yet\", and is a good answer: it sends you to the lesson that teaches it."))
    print(dim("  Three questions cannot prove that you know a module. The result is a proposal; you decide.\n"))
    items = learning.placement_start(part)["items"]
    try:
        for n, item in enumerate(items, start=1):
            module, block = item["module"], item["block"]
            print(dim(f"  Question {n} of {len(items)} · {module['title']}"))
            reply: dict = {}

            def sender(payload: dict, module_id=module["id"], key=block["key"]) -> dict:
                reply.update(learning.placement_answer(module_id, key, payload))
                return reply

            _ask(None, block, sender=sender, unknown=True)
            if reply.get("enough") and n < len(items):
                print(dim("  That is enough to place you: the next modules are for studying, not for guessing.\n"))
                break
    except (EOFError, KeyboardInterrupt):
        print()
    result = learning.placement_finish()
    print(bold("  Your starting plan (a proposal)\n"))
    for m in result["modules"]:
        if not m["total"]:
            answers = "no questions"
        elif m["answered"] < m["total"]:
            answers = f"{m['right']} of {m['answered']} right, then stopped" if m["answered"] else "not asked"
        else:
            answers = f"{m['right']} of {m['total']} right"
        print(f"   {m['title']:<44} {answers:<28} {bold(learning.PLAN_MODES[m['proposed']])}")
    level = result["level"]
    print(f"\n   Level: {bold(learning.LEVEL_INFO[level][0])}" + ("" if result["part"]["sets_level"] else dim("  (unchanged)")))
    print(dim("   Check first opens a lesson as its questions and its exercise; Skip passes over lessons you have not started."))
    try:
        yes = input("\n  Use this plan? [y/n] ").strip().lower().startswith("y")
    except (EOFError, KeyboardInterrupt):
        yes = False
        print()
    if yes:
        learning.placement_apply({m["id"]: m["proposed"] for m in result["modules"]}, level, part)
        print(paint("  Plan saved.", "32") + dim("  Change single lines of it in the GUI (Learn → placement check), or the level with: python gym.py learn --level ..."))
    else:
        print(dim("  Nothing changed. The GUI lets you adjust the plan line by line (Learn → placement check)."))


def _learn_patterns() -> None:
    from gymlib import learning

    start = learning.patterns_start()
    items = start["items"]
    if not items:
        print("Mixed practice opens once you have finished lessons on at least two techniques.")
        return
    if not sys.stdin.isatty():
        print(f"{len(items)} problem(s) are ready. Run this in a terminal, or use the GUI.")
        return
    print(bold(f"\n  Which technique fits? {len(items)} short problems from different lessons."))
    print(dim("  Choose a plan; do not solve the problem. One try each.\n"))
    right = done = 0
    try:
        for item in items:
            block = item["block"]
            reply: dict = {}

            def sender(payload: dict, key=block["key"]) -> dict:
                reply.update(learning.pattern_answer(key, payload))
                return reply

            right += _ask(None, block, sender=sender)
            done += 1
            print(dim(f"  From the lesson: {reply['lesson']['title']} ({reply['lesson']['id']})\n"))
    except (EOFError, KeyboardInterrupt):
        print()
    print(bold(f"  {right} of {done} right.") + dim("  The ones you missed come back first next time."))


def _learn_review() -> None:
    from gymlib import learning

    items = learning.review_start()["items"]
    if not items:
        print("No lesson is due for review.")
        return
    if not sys.stdin.isatty():
        print(f"{len(items)} question(s) are due. Run this in a terminal, or use the GUI.")
        return
    print(bold(f"\n  {len(items)} question(s) from lessons you finished. One try each.\n"))
    try:
        for item in items:
            print(dim(f"  From: {item['lesson']['title']}"))
            _ask(item["lesson"]["id"], item["block"], review=True)
    except (EOFError, KeyboardInterrupt):
        print()
    for x in learning.review_finish()["lessons"]:
        when = f"{datetime.fromisoformat(x['next']):%a %d %b}" if x["next"] else "-"
        print(f"  {x['title']}: {x['right']}/{x['total']} right, back on {when}")



def cmd_gui(args) -> None:
    from gymlib.webapp import serve

    serve(port=args.port, open_browser=not args.no_browser, token=args.token)


# ----------------------------------------------------------------------------- main


def language(name: str) -> str:
    try:
        return parse_lang(name)
    except KeyError:
        raise argparse.ArgumentTypeError(f"unknown language {name!r} (choose from {', '.join(LANGS)})") from None


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gym.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("list", help="all exercises with status")
    p.add_argument("track", nargs="?")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("start", help="read the problem and start the clock")
    p.add_argument("id")
    p.add_argument("--fresh", action="store_true", help="reset to a fresh stub first (attempt is backed up)")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("test", help="run the tests on your attempt")
    p.add_argument("id")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--solution", action="store_true", help="run the tests on the reference solution instead")
    p.set_defaults(func=cmd_test)

    p = sub.add_parser("hint", help="reveal the next hint")
    p.add_argument("id")
    p.set_defaults(func=cmd_hint)

    p = sub.add_parser("solution", help="show the reference solution")
    p.add_argument("id")
    p.add_argument("-y", "--yes", action="store_true")
    p.set_defaults(func=cmd_solution)

    p = sub.add_parser("takeaway", help="your own line about the trick of an exercise: show it, or keep a new one")
    p.add_argument("id")
    p.add_argument("text", nargs="*", help="the line (without it, the one you kept is shown)")
    p.set_defaults(func=cmd_takeaway)

    p = sub.add_parser("reset", help="fresh stub for a redo (your attempt is backed up)")
    p.add_argument("id")
    p.set_defaults(func=cmd_reset)

    p = sub.add_parser("lang", help="the language to work in: python, cpp or rust")
    p.add_argument("name", nargs="?")
    p.set_defaults(func=cmd_lang)

    p = sub.add_parser("next", help="what to do next")
    p.add_argument("track", nargs="?")
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("review", help="exercises due for a redo")
    p.add_argument("--days", type=int, default=0, help="also show what is due in the next N days")
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("mock", help="timed mock round with random problems (fresh stubs); hints/solutions locked")
    p.add_argument("--end", action="store_true", help="finish the running round and show the summary")
    p.add_argument("--abandon", action="store_true", help="stop the running round early")
    p.add_argument("--track", default="alg")
    p.add_argument("--n", type=int, default=2)
    p.add_argument("--minutes", type=int, default=None)
    p.add_argument("--difficulty", default="medium", choices=["easy", "medium", "hard", "any"])
    p.set_defaults(func=cmd_mock)

    p = sub.add_parser("progress", help="progress per track")
    p.set_defaults(func=cmd_progress)

    p = sub.add_parser("quiz", help="theory flashcards from theory/*.md")
    p.add_argument("topic", nargs="?", help="file-name filter: prob, linear, llm, world, uncertainty, rl, scale, design")
    p.add_argument("--n", type=int, default=5)
    p.add_argument("--core", action="store_true", help="only [core] questions")
    p.add_argument("--list", action="store_true", help="question counts and your record per file")
    p.set_defaults(func=cmd_quiz)

    p = sub.add_parser("cheat", help="cheat sheets: Python, algorithms, NumPy, PyTorch (searchable)")
    p.add_argument("words", nargs="*", help="optional sheet (python, alg, cpp, rust, numpy, torch) then search words")
    p.set_defaults(func=cmd_cheat)

    p = sub.add_parser("learn", help="lessons on algorithms, NumPy, PyTorch and model architectures (course map, or one lesson)")
    p.add_argument("lesson", nargs="?", help="lesson id, e.g. hash1")
    p.add_argument("--full", action="store_true", help="show the whole lesson even on the 'refresh' level")
    p.add_argument("--review", action="store_true", help="answer the questions of lessons that are due")
    p.add_argument("--level", choices=["new", "standard", "refresh"], help="how well you know algorithms: sets how lessons open")
    p.add_argument("--knows", choices=["new", "used"], help="how well you know the language you work in now")
    p.add_argument("--placement", action="store_true", help="a few questions per module; proposes where to start")
    p.add_argument("--part", choices=list(PARTS), action="append", help="with --placement or --plan: one part of the course only")
    p.add_argument("--patterns", action="store_true", help="mixed practice: which technique fits each short problem?")
    p.add_argument("--plan", nargs="?", const="show", choices=["show", "off"], help="your plan by weeks and hours (`--plan off` removes it)")
    p.add_argument("--hours", type=float, help="with --plan: hours a week you can give")
    p.add_argument("--weeks", type=int, help="with --plan: weeks until you want to be done")
    p.add_argument("--deep", action="store_true", help="with --plan: include the lessons that go deeper")
    p.add_argument("--steps", action="store_true", help="authors: print the steps of the lesson's trace blocks (read-only)")
    p.set_defaults(func=cmd_learn)

    p = sub.add_parser("gui", help="the web GUI: editor, tests, paced hints")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    p.add_argument("--token", default=None, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_gui)

    p = sub.add_parser("build", help="create missing exercise stubs from solutions/")
    p.add_argument("--force", action="store_true", help="regenerate every stub (edited files are backed up)")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("selfcheck", help="maintainers: validate solutions, tests and stubs")
    p.add_argument("tracks", nargs="*", help="track/group filters (union); default: everything")
    p.set_defaults(func=cmd_selfcheck)

    for name in ("start", "test", "hint", "solution", "reset", "mock", "selfcheck"):
        sub.choices[name].add_argument("--lang", type=language, metavar="LANG", help="python, cpp or rust (default: the one set with `gym.py lang`)" if name != "selfcheck" else "check the C++ or Rust solutions instead of the Python ones")

    args = parser.parse_args()
    if not args.cmd:
        cmd_overview(args)
    else:
        args.func(args)


if __name__ == "__main__":
    main()
