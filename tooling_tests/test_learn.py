"""Tests for the Learn mode: the lesson parser (gymlib/lessons.py), progress, grading and reviews
(gymlib/learning.py), and their routes in the GUI server.

The server tests run in a throwaway copy of the repo with a small made-up course, so they do not depend on the
wording of the real lessons and never touch your progress.  Run:  .venv/bin/python -m pytest tooling_tests -q

Three made-up courses: `gym` (one module with a block of every kind) for lessons, grading and reviews, `paths`
(four modules with placement and pattern questions and a step-through block) for the placement check, the mixed
pattern practice, the step-through view and the first-pass targets, and `shapes` (by-hand exercises on a tree, a
heap and a linked list, and a build-it lab).  The step recorder itself has its own tests in test_tracer.py.
"""

from __future__ import annotations

import http.client
import json
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from gymlib import learning
from gymlib import lessons as ls
from gymlib import state as st
from gymlib.catalog import gym_catalog, load_catalog

REPO = Path(__file__).resolve().parent.parent
ALG01 = "01_algorithms/01_arrays_hashing/alg01_two_sum.py"
TOKEN = "test-token"

LESSON_1 = '''+++
id = "demo1"
title = "First demo lesson"
minutes = 10
requires = []
leads_to = ["alg01"]
summary = "A lesson with one block of every kind."
+++

**After this lesson you can** pass the tests.

```python
x = 1  # an ordinary code block stays part of the prose
```

```python run
print("ran", 6 * 7)
```

::: predict
What does this print?

```python
print(sorted([3, 1, 2])[0], [1, 2])
```

The smallest value comes first.
:::

::: quiz
Which call changes the list in place?

```python
nums = [3, 1, 2]
```

- [ ] `sorted(nums)` :: It builds a new list and leaves `nums` alone.
- [x] `nums.sort()` :: Yes, and it returns None.
- [ ] `nums + [0]` :: The plus sign builds a new list.
---
In place means no new list.
:::

::: note Coming from Java
A side note.
:::

::: arrange
Add up a list.

```python
def total(nums):
    result = 0
    for x in nums:
        result += x
    return result

print(total([1, 2, 3]))
```
:::

::: exercise ldemo01 complete
Fill in one line.
:::

::: exercise ldemo02 write
Write it all.
:::

::: explain
Why does `sorted` cost more than a single pass?
---
It compares items many times: about n log n steps instead of n.
:::
'''

LESSON_2 = '''+++
id = "demo2"
title = "Second demo lesson"
minutes = 5
tier = "deep"
requires = ["demo1"]
summary = "Short, for testing out."
+++

Some teaching that the check-first view leaves out.

::: predict
```python
print(len("abc") * 2)
```
Three characters, doubled.
:::

::: quiz
How many values does `range(3)` produce?
- [ ] 2 :: It starts at 0, not at 1.
- [ ] 4 :: The end value itself is left out.
- [x] 3 :: 0, 1 and 2.
:::

::: arrange
```python
a = 1
b = a + 1
print(a, b)
```
:::

::: exercise ldemo03 write
:::
'''

MODULE_README = '''+++
title = "Demo module"
summary = "Two lessons for the tooling tests."
optional_for = ["refresh"]
+++

An introduction.
'''


def exercise_source(ex_id: str, title: str, signature: str, body: str, complete: bool) -> str:
    """A minimal solution file; `complete` puts the markers around one line inside a given loop."""
    if complete:
        code = f"{signature}\n    out: list[int] = []\n    for x in nums:\n        # >>> SOLUTION\n        {body}\n        # <<< SOLUTION\n    return out\n"
    else:
        code = f"{signature}\n    # >>> SOLUTION\n    {body}\n    # <<< SOLUTION\n"
    return (
        f'"""{ex_id} · {title}  (easy · 5 min)\n\nProblem\n-------\n{title}.\n"""\n\n'
        f'from __future__ import annotations\n\n# >>> HIDE\nHINTS = ["A hint."]\n# <<< HIDE\n\n\n{code}'
    )


DEMO_FILES = {
    "learn/01_demo/README.md": MODULE_README,
    "learn/01_demo/01_first.md": LESSON_1,
    "learn/01_demo/02_second.md": LESSON_2,
    "solutions/learn/01_demo/ldemo01_double.py": exercise_source(
        "ldemo01", "Double Every Value", "def double_all(nums: list[int]) -> list[int]:", "out.append(2 * x)", True
    ),
    "solutions/learn/01_demo/ldemo02_triple.py": exercise_source("ldemo02", "Triple a Value", "def triple(x: int) -> int:", "return 3 * x", False),
    "solutions/learn/01_demo/ldemo03_negate.py": exercise_source("ldemo03", "Negate a Value", "def negate(x: int) -> int:", "return -x", False),
    "tests/learn/01_demo/test_ldemo01_double.py": "from gymlib.loader import load_for\n\nm = load_for(__file__)\n\n\ndef test_doubles():\n    assert m.double_all([1, 2]) == [2, 4]\n",
    "tests/learn/01_demo/test_ldemo02_triple.py": "from gymlib.loader import load_for\n\nm = load_for(__file__)\n\n\ndef test_triples():\n    assert m.triple(4) == 12\n",
    "tests/learn/01_demo/test_ldemo03_negate.py": "from gymlib.loader import load_for\n\nm = load_for(__file__)\n\n\ndef test_negates():\n    assert m.negate(4) == -4\n",
}


# ----------------------------------------------------------------------------- parser (no server)


def write_lesson(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "01_demo" / "01_first.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)
    return path


def test_parser_reads_every_block_kind(tmp_path):
    lesson = ls.parse_lesson(write_lesson(tmp_path, LESSON_1))
    assert (lesson.id, lesson.title, lesson.minutes, lesson.tier) == ("demo1", "First demo lesson", 10, "core")
    assert lesson.leads_to == ("alg01",) and lesson.requires == () and lesson.module == "01_demo"
    kinds = [b["kind"] for b in lesson.blocks]
    assert kinds == ["md", "run", "predict", "quiz", "note", "arrange", "exercise", "exercise", "explain"]
    assert "x = 1" in lesson.blocks[0]["text"], "a plain ```python block belongs to the prose"
    assert lesson.blocks[1]["code"] == 'print("ran", 6 * 7)'
    predict, quiz, note, arrange, complete, write, explain = lesson.blocks[2:]
    assert predict["code"].startswith("print(sorted") and predict["explain"] == "The smallest value comes first."
    assert "```python" in quiz["prompt"], "a quiz prompt may contain a code block"
    assert [o["correct"] for o in quiz["options"]] == [False, True, False]
    assert quiz["options"][1] == {"correct": True, "text": "`nums.sort()`", "feedback": "Yes, and it returns None."}
    assert quiz["explain"] == "In place means no new list."
    assert (note["title"], note["text"]) == ("Coming from Java", "A side note.")
    assert arrange["lines"][0] == "def total(nums):" and len(arrange["lines"]) == 6, "blank lines are dropped"
    assert (complete["id"], complete["role"], write["id"], write["role"]) == ("ldemo01", "complete", "ldemo02", "write")
    assert explain["model"].startswith("It compares items")
    assert len({b["key"] for b in lesson.blocks}) == len(lesson.blocks), "block keys are unique"
    assert [b["kind"] for b in lesson.questions()] == ["predict", "quiz", "explain"]
    assert [b["id"] for b in lesson.exercises("write")] == ["ldemo02"]
    again = ls.parse_lesson(write_lesson(tmp_path, LESSON_1.replace("**After this lesson", "Reworded. **After this lesson")))
    assert [b["key"] for b in again.blocks[1:]] == [b["key"] for b in lesson.blocks[1:]], "editing prose keeps the question keys"


@pytest.mark.parametrize(
    "broken, message",
    [
        (LESSON_1.replace("+++\nid", "id", 1), "must start with a '+++' header"),
        (LESSON_1.replace('minutes = 10\n', ""), "minutes"),
        (LESSON_1.replace('id = "demo1"', 'id = "Demo-1"'), "lowercase letters"),
        (LESSON_1.replace("The smallest value comes first.\n:::", "The smallest value comes first."), "cannot be nested"),
        (LESSON_1.replace("::: explain", "::: essay"), "unknown block"),
        (LESSON_1.replace("::: exercise ldemo01 complete", "::: exercise ldemo01"), "exercise <id>"),
        (LESSON_1 + "\n:::\n", "closes nothing"),
        (LESSON_1 + "\n::: predict\nNo code here.\n:::\n", "needs a ```python code block"),
        (LESSON_1 + '\n```python\nprint("never closed")\n', "never closed"),
    ],
)
def test_parser_rejects_malformed_lessons(tmp_path, broken, message):
    with pytest.raises(ls.LessonError) as err:
        ls.parse_lesson(write_lesson(tmp_path, broken))
    assert message in str(err.value), f"expected {message!r} in the error, got: {err.value}"


def test_arrange_order_is_shuffled_and_stable(tmp_path):
    lesson = ls.parse_lesson(write_lesson(tmp_path, LESSON_1))
    block = next(b for b in lesson.blocks if b["kind"] == "arrange")
    order = ls.arrange_order(block)
    assert sorted(order) == list(range(6)) and order != list(range(6)), f"the lines must come shuffled, got {order}"
    assert order == ls.arrange_order(block), "the same block always shuffles the same way"


def test_predictions_ignore_spacing_and_quote_style_only():
    assert ls.loose_output("[1,2]\n") == ls.loose_output("[1, 2]")
    assert ls.loose_output('{"a": 1}') == ls.loose_output("{'a':1}")
    assert ls.loose_output("(3 , 3)  ") == ls.loose_output("(3, 3)")
    assert ls.loose_output("1 2") != ls.loose_output("12")
    assert ls.loose_output("true") != ls.loose_output("True")
    assert ls.loose_output("a\nb") != ls.loose_output("a b")


# ----------------------------------------------------------------------------- the real lessons


def test_layout_checks_for_lesson_prose():
    # A wrapped paragraph line that starts with "1. " or "- " becomes a list in Markdown.
    assert ls.stray_list_lines("We count the steps from\n1. the start\n\n1. a real list\n2. second") == ["1. the start"]
    assert ls.stray_list_lines("the total is a\n- b, which is small") == ["- b, which is small"]
    assert ls.stray_list_lines("Intro:\n\n- one\n- two\n  wrapped\n- three\n\n```text\na\n- b\n```") == []
    # Code and diagrams wider than the lesson column scroll sideways; prose may be any width.
    wide = "x" * (ls.MAX_CODE_WIDTH + 1)
    assert ls.long_code_lines("word " * 40 + "\n```text\n" + wide + "\nshort\n```", "y = 1\n" + wide) == [wide, wide]


def test_real_lessons_are_valid():
    course = ls.load_course()
    assert len(course.lessons) >= 1, "no lessons found in learn/"
    problems, _ = ls.validate()
    assert not problems, "python gym.py selfcheck learn reports:\n" + "\n".join(problems)


def test_real_lessons_have_the_expected_shape():
    for lesson in ls.load_course().lessons:
        kinds = [b["kind"] for b in lesson.questions()]
        if lesson.kind == "lab":
            assert len(kinds) >= 2, f"{lesson.relpath}: a lab needs at least two questions on cost and design"
            assert [len(lesson.exercises(role)) for role in ("build", "complete", "write")] == [1, 0, 0], f"{lesson.relpath}: a lab has one build exercise and no other"
            assert not any(b["kind"] in ("trace", "arrange") for b in lesson.blocks), f"{lesson.relpath}: a lab never shows the code of what is built"
        else:
            assert kinds.count("predict") >= 2 and kinds.count("quiz") >= 2, f"{lesson.relpath}: needs at least two predict and two quiz blocks"
            assert kinds.count("explain") == 1, f"{lesson.relpath}: needs exactly one explain block"
            assert len(lesson.exercises("complete")) == 1 and len(lesson.exercises("write")) == 1, f"{lesson.relpath}: needs one complete and one write exercise"
        for b in lesson.blocks:
            if b["kind"] == "quiz":
                assert 3 <= len(b["options"]) <= 4, f"{lesson.relpath}: a quiz has {len(b['options'])} options, use 3 or 4"


def test_lesson_exercises_stay_out_of_the_gym():
    assert not any(e.is_lesson for e in gym_catalog())
    lesson_exercises = {e.id for e in load_catalog()[0] if e.is_lesson}
    embedded = [b["id"] for lesson in ls.load_course().lessons for b in lesson.exercises()]
    assert sorted(embedded) == sorted(lesson_exercises), "every lesson exercise belongs to exactly one lesson"


# ----------------------------------------------------------------------------- GUI server on a made-up course


def start_gym(root: Path, files: dict[str, str]):
    """Copy the tooling into `root`, add the made-up course in `files`, build the stubs and start the GUI server."""
    shutil.copy2(REPO / "gym.py", root / "gym.py")
    shutil.copy2(REPO / "pyproject.toml", root / "pyproject.toml")
    shutil.copytree(REPO / "gymlib", root / "gymlib", ignore=shutil.ignore_patterns("__pycache__"))
    (root / "tests").mkdir()
    shutil.copy2(REPO / "tests" / "conftest.py", root / "tests" / "conftest.py")
    test_rel = Path(ALG01).with_name("test_" + Path(ALG01).name)
    for src, dst in ((REPO / "solutions" / ALG01, root / "solutions" / ALG01), (REPO / "tests" / test_rel, root / "tests" / test_rel)):
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    shutil.copytree(REPO / "theory", root / "theory")
    shutil.copytree(REPO / "cheatsheets", root / "cheatsheets")
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    env = dict(os.environ, GYM_TEST_TIMEOUT="5", GYM_TRY_TIMEOUT="3")
    built = subprocess.run([sys.executable, "gym.py", "build"], cwd=root, env=env, capture_output=True, text=True)
    assert built.returncode == 0, built.stdout + built.stderr
    proc = subprocess.Popen(
        [sys.executable, "gym.py", "gui", "--no-browser", "--port", "0", "--token", TOKEN],
        cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    line = proc.stdout.readline()
    assert "running at http://127.0.0.1:" in line, line
    port = int(line.split("127.0.0.1:")[1].split("/")[0])
    return {"root": root, "port": port, "env": env}, proc


@pytest.fixture(scope="module")
def gym(tmp_path_factory):
    info, proc = start_gym(tmp_path_factory.mktemp("learn-gym"), DEMO_FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def call(gym, method, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", gym["port"], timeout=120)
    headers = {"Content-Type": "application/json", "X-Gym-Token": TOKEN}
    conn.request(method, path, body=None if body is None else json.dumps(body), headers=headers)
    res = conn.getresponse()
    raw = res.read()
    conn.close()
    return res.status, json.loads(raw)


def ok(gym, method, path, body=None):
    status, data = call(gym, method, path, body)
    assert status == 200, f"{method} {path} -> {status}: {data}"
    return data


def answer(gym, lesson, block, **payload):
    return ok(gym, "POST", f"/api/learn/lesson/{lesson}/answer", {"key": block["key"], **payload})


def block_of(view, kind, role=None):
    return next(b for b in view["blocks"] if b["kind"] == kind and role in (None, b.get("role")))


def lesson_row(gym, lesson_id):
    course = ok(gym, "GET", "/api/learn")
    return next(x for m in course["modules"] for x in m["lessons"] if x["id"] == lesson_id)


def solve(gym, ex_id, body_line):
    d = ok(gym, "GET", f"/api/exercise/{ex_id}")
    marker = "# TODO: your code here\n"
    assert marker in d["code"], d["code"]
    indent = d["code"].split(marker)[0].rsplit("\n", 1)[1]
    code = d["code"].replace(f"{marker}{indent}raise NotImplementedError\n", f"{body_line}\n")
    ok(gym, "PUT", f"/api/exercise/{ex_id}/code", {"code": code, "base": d["hash"]})
    run = ok(gym, "POST", f"/api/exercise/{ex_id}/test")
    assert run["ok"], run
    return run


def edit_state(gym, change):
    path = gym["root"] / ".gym" / "state.json"
    state = json.loads(path.read_text())
    change(state)
    path.write_text(json.dumps(state))


def days_ago(n):
    return (datetime.now() - timedelta(days=n)).isoformat()


def test_page_serves_the_learn_script(gym):
    conn = http.client.HTTPConnection("127.0.0.1", gym["port"], timeout=30)
    conn.request("GET", "/learn.js")
    res = conn.getresponse()
    body = res.read().decode()
    assert res.status == 200 and res.getheader("Content-Type").startswith("text/javascript") and "function showLearn" in body
    conn.request("GET", "/")
    html = conn.getresponse().read().decode()
    assert html.index('src="/learn.js"') < html.index('src="/app.js"') and 'id="view-learn"' in html


def test_course_map_and_level(gym):
    course = ok(gym, "GET", "/api/learn")
    assert course["level"] is None and [lv["id"] for lv in course["levels"]] == ["new", "standard", "refresh"]
    assert (course["done"], course["total"], course["reviews_due"], course["problems"]) == (0, 2, 0, [])
    (module,) = course["modules"]
    assert (module["title"], module["optional"], module["done"], module["total"]) == ("Demo module", "", 0, 2)
    first, second = module["lessons"]
    assert (first["id"], first["status"], first["tier"], first["leads_to"]) == ("demo1", "new", "core", ["alg01"])
    assert (second["tier"], second["requires"]) == ("deep", ["demo1"])
    assert first["progress"] == {"questions": {"done": 0, "total": 3}, "exercises": {"done": 0, "total": 1}}
    assert course["next"]["id"] == "demo1"
    assert call(gym, "POST", "/api/learn/level", {"level": "expert"})[0] == 400
    assert ok(gym, "POST", "/api/learn/level", {"level": "standard"})["level"] == "standard"
    assert call(gym, "POST", "/api/learn/lesson/nope1/open", {})[0] == 400


def test_answers_stay_hidden_until_a_question_is_resolved(gym):
    view = ok(gym, "POST", "/api/learn/lesson/demo1/open", {})
    assert view["mode"] == "lesson" and view["status"] == "learning" and view["learner_level"] == "standard"
    assert [b["kind"] for b in view["blocks"]] == ["md", "run", "predict", "quiz", "note", "arrange", "exercise", "exercise", "explain"]
    predict, quiz, arrange, explain = (block_of(view, k) for k in ("predict", "quiz", "arrange", "explain"))
    assert "expected" not in predict and "explain" not in predict and predict["state"] is None
    assert quiz["options"] == ["`sorted(nums)`", "`nums.sort()`", "`nums + [0]`"]
    assert "answer_index" not in quiz and "feedback" not in quiz
    assert "solution" not in arrange and [x["text"] for x in arrange["lines"]] != ["def total(nums):", "    result = 0", "    for x in nums:", "        result += x", "    return result", "print(total([1, 2, 3]))"]
    assert "model" not in explain
    assert view["leads_to"] == [{"id": "alg01", "title": "Two Sum", "difficulty": "easy", "minutes": 15, "passed": False}]
    assert (view["prev"], view["next"]) == (None, "demo2")

    wrong = answer(gym, "demo1", predict, answer="3 [1, 2]")
    assert wrong["correct"] is False and wrong["resolved"] is False and "expected" not in wrong
    assert wrong["state"] == {"tries": 1, "ok": False, "first_ok": False}
    # An empty box is not an attempt: it is refused and no try is counted.
    assert call(gym, "POST", "/api/learn/lesson/demo1/answer", {"key": predict["key"], "answer": "  \n"})[0] == 400
    assert answer(gym, "demo1", predict, answer="1 [1, 2]\n1")["hint"] == "The program prints 1 line."
    right = answer(gym, "demo1", predict, answer="1 [1,2]")  # spacing does not matter
    assert right["correct"] and right["resolved"] and right["expected"] == "1 [1, 2]" and right["explain"]
    assert right["state"] == {"tries": 3, "ok": True, "first_ok": False}

    assert call(gym, "POST", "/api/learn/lesson/demo1/answer", {"key": quiz["key"], "reveal": True})[0] == 400
    assert call(gym, "POST", "/api/learn/lesson/demo1/answer", {"key": quiz["key"], "choice": 7})[0] == 400
    assert call(gym, "POST", "/api/learn/lesson/demo1/answer", {"key": "nope", "choice": 0})[0] == 400
    wrong = answer(gym, "demo1", quiz, choice=0)
    assert not wrong["correct"] and wrong["feedback_for_choice"].startswith("It builds a new list") and "answer_index" not in wrong
    right = answer(gym, "demo1", quiz, choice=1)
    assert right["correct"] is True and right["answer_index"] == 1 and len(right["feedback"]) == 3 and right["explain"]


def test_arrange_explain_and_run_blocks(gym):
    view = ok(gym, "POST", "/api/learn/lesson/demo1/open", {})
    assert block_of(view, "predict")["expected"] == "1 [1, 2]", "a resolved question shows its answer on reload"
    assert block_of(view, "quiz")["answer_index"] == 1
    arrange, explain = block_of(view, "arrange"), block_of(view, "explain")
    shuffled = [x["i"] for x in arrange["lines"]]
    wrong = answer(gym, "demo1", arrange, order=shuffled)
    assert not wrong["correct"] and not wrong["resolved"] and (wrong["error"] or wrong["output"] is not None) and "solution" not in wrong
    assert call(gym, "POST", "/api/learn/lesson/demo1/answer", {"key": arrange["key"], "order": [0, 0, 1, 2, 3, 4]})[0] == 400
    right = answer(gym, "demo1", arrange, order=sorted(shuffled))
    assert right["correct"] and right["solution"][0] == "def total(nums):"

    shown = answer(gym, "demo1", explain, reveal=True)
    assert shown["resolved"] is False and shown["model"].startswith("It compares items")
    assert lesson_row(gym, "demo1")["progress"]["questions"]["done"] == 2, "looking at the model answer is not yet an answer"
    graded = answer(gym, "demo1", explain, self_ok=False)
    assert graded["resolved"] and graded["state"] == {"tries": 1, "ok": True, "first_ok": False}
    assert graded["lesson"]["progress"]["questions"] == {"done": 3, "total": 3} and graded["just_done"] is False

    out = ok(gym, "POST", "/api/learn/run", {"code": block_of(view, "run")["code"]})
    assert out["ok"] and out["stdout"] == "ran 42\n"
    out = ok(gym, "POST", "/api/learn/run", {"code": "def f():\n    return 1 / 0\nf()\n"})
    assert not out["ok"] and "ZeroDivisionError" in out["error"] and 'File "<lesson>", line 2' in out["error"]
    out = ok(gym, "POST", "/api/learn/run", {"code": "while True:\n    pass\n"})
    assert out["timed_out"] and out["timeout_s"] == 3
    assert call(gym, "POST", "/api/learn/run", {"code": "   "})[0] == 400


def test_lesson_exercises_are_untimed_and_finish_the_lesson(gym):
    assert lesson_row(gym, "demo1")["status"] == "learning", "the write exercise is still open"
    listed = {e["id"] for e in ok(gym, "GET", "/api/exercises")["exercises"]}
    assert listed == {"alg01"}, f"lesson exercises do not belong in the sidebar: {listed}"

    d = ok(gym, "GET", "/api/exercise/ldemo01")
    assert d["untimed"] is True and d["lesson"] == {"id": "demo1", "title": "First demo lesson", "role": "complete"}
    assert "        # TODO: your code here\n        raise NotImplementedError\n    return out" in d["code"], "only the marked line is missing"
    run = solve(gym, "ldemo01", "        out.append(2 * x)")
    assert run["record"]["seconds"] is None, "lesson exercises are not timed"
    assert lesson_row(gym, "demo1")["status"] == "learning", "a complete exercise is a warm-up, not a requirement"

    solve(gym, "ldemo02", "    return 3 * x")
    row = lesson_row(gym, "demo1")
    assert row["status"] == "done" and row["due"] and not row["review_due"]
    d = ok(gym, "GET", "/api/exercise/ldemo02")
    assert (d["status"], d["due"], d["lesson"]["role"]) == ("solved", None, "write"), "lesson exercises are never due for a redo"

    alg = ok(gym, "GET", "/api/exercise/alg01")
    assert alg["untimed"] is False and alg["lesson"] is None
    assert alg["lessons"] == [{"id": "demo1", "title": "First demo lesson", "status": "done"}]

    today = ok(gym, "GET", "/api/today")
    assert today["learn"]["next"]["id"] == "demo2" and (today["learn"]["done"], today["learn"]["total"]) == (1, 2)
    assert all(not x["id"].startswith("ldemo") for x in today["algo"] + today["ml"] + today["redos"])
    progress = ok(gym, "GET", "/api/progress")
    assert progress["lessons"] == {"done": 1, "total": 2}
    assert (progress["solved"], progress["total"]) == (0, 1), "lesson exercises do not count as gym exercises"
    assert progress["streak"] == 1 and progress["activity"][-1]["passes"] == 2, "but they count as activity"


def test_refresh_level_checks_first_and_tests_out(gym):
    course = ok(gym, "POST", "/api/learn/level", {"level": "refresh"})
    assert course["modules"][0]["optional"] == "optional at your level" and course["next"] is None, "an optional module is not suggested"
    view = ok(gym, "POST", "/api/learn/lesson/demo2/open", {})
    assert view["mode"] == "check" and view["studied"] is False
    assert [(b["kind"], b.get("role")) for b in view["blocks"]] == [("predict", None), ("quiz", None), ("exercise", "write")]
    assert answer(gym, "demo2", block_of(view, "predict"), answer="6")["state"]["first_ok"]
    assert answer(gym, "demo2", block_of(view, "quiz"), choice=2)["correct"]
    solve(gym, "ldemo03", "    return -x")
    assert lesson_row(gym, "demo2")["status"] == "tested_out"
    assert ok(gym, "POST", "/api/learn/lesson/demo2/open", {})["mode"] == "lesson", "a finished lesson opens in full"
    assert lesson_row(gym, "demo1")["status"] == "done", "a lesson that was read in full is done, not tested out"
    assert ok(gym, "POST", "/api/learn/lesson/demo2/skip", {"skipped": True})["status"] == "tested_out", "a finished lesson cannot be skipped"


def test_questions_come_back_for_review(gym):
    assert ok(gym, "POST", "/api/learn/review/start", {})["items"] == []
    edit_state(gym, lambda s: s["learn"]["lessons"]["demo1"].update(done=days_ago(4)))
    course = ok(gym, "GET", "/api/learn")
    assert course["reviews_due"] == 1 and lesson_row(gym, "demo1")["review_due"] and not lesson_row(gym, "demo2")["review_due"]
    assert ok(gym, "GET", "/api/today")["learn"]["reviews_due"] == 1

    items = ok(gym, "POST", "/api/learn/review/start", {})["items"]
    assert len(items) == 3 and {i["lesson"]["id"] for i in items} == {"demo1"}
    assert {i["block"]["kind"] for i in items} == {"predict", "quiz", "explain"}
    for item in items:
        b = item["block"]
        assert b["state"] is None and not {"expected", "answer_index", "model"} & set(b), "review questions come without their answers"
        payload = {"predict": {"answer": "1 [1, 2]"}, "quiz": {"choice": 1}, "explain": {"self_ok": True}}[b["kind"]]
        r = answer(gym, "demo1", b, review=True, **payload)
        assert r["correct"] and r["resolved"] and r["state"] is None
    done = ok(gym, "POST", "/api/learn/review/finish", {})["lessons"]
    assert [(x["id"], x["right"], x["total"]) for x in done] == [("demo1", 3, 3)]
    gap = datetime.fromisoformat(done[0]["next"]) - datetime.now()
    assert timedelta(days=6, hours=23) < gap < timedelta(days=7, hours=1), f"after one clean review the next is in 7 days, got {gap}"
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 0
    state = json.loads((gym["root"] / ".gym" / "state.json").read_text())
    rec = state["learn"]["lessons"]["demo1"]
    assert len(rec["reviews"]) == 1 and "review_run" not in rec and "review_keys" not in rec
    assert sorted(a["tries"] for a in rec["answers"].values()) == [1, 2, 2, 3], "review answers do not change the lesson record"

    # A week later the lesson is due again; a miss brings it back after two days.
    def a_week_passes(state):
        rec = state["learn"]["lessons"]["demo1"]
        rec["done"] = days_ago(12)
        rec["reviews"][-1]["date"] = days_ago(8)

    edit_state(gym, a_week_passes)
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 1
    items = ok(gym, "POST", "/api/learn/review/start", {})["items"]
    for item in items:
        b = item["block"]
        payload = {"predict": {"answer": "no idea"}, "quiz": {"choice": 1}, "explain": {"self_ok": True}}[b["kind"]]
        r = answer(gym, "demo1", b, review=True, **payload)
        if b["kind"] == "predict":
            assert r["correct"] is False and r["resolved"] and r["expected"] == "1 [1, 2]", "one try, then the answer"
            assert answer(gym, "demo1", b, review=True, answer="1 [1, 2]")["correct"], "a second try is graded"
    done = ok(gym, "POST", "/api/learn/review/finish", {})["lessons"]
    assert (done[0]["right"], done[0]["total"]) == (2, 3), "only the first try counts in a review"
    gap = datetime.fromisoformat(done[0]["next"]) - datetime.now()
    assert timedelta(days=1, hours=23) < gap < timedelta(days=2, hours=1), f"a missed review comes back in 2 days, got {gap}"


def test_gym_practice_postpones_the_lesson_review(gym):
    edit_state(gym, lambda s: s["learn"]["lessons"]["demo1"]["reviews"][-1].update(date=days_ago(3)))
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 1
    d = ok(gym, "GET", "/api/exercise/alg01")
    solution = (REPO / "solutions" / ALG01).read_text()
    ok(gym, "PUT", "/api/exercise/alg01/code", {"code": solution, "base": d["hash"]})
    assert ok(gym, "POST", "/api/exercise/alg01/test")["ok"]
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 0, "passing a gym exercise the lesson leads to counts as practice"
    assert ok(gym, "GET", "/api/exercise/alg01")["status"] == "solved"


def test_an_unfinished_review_leaves_the_lesson_due(gym):
    edit_state(gym, lambda s: s["exercises"]["alg01"]["passes"][-1].update(date=days_ago(3)))
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 1
    items = ok(gym, "POST", "/api/learn/review/start", {})["items"]
    answer(gym, "demo1", items[0]["block"], review=True, choice=1, answer="1 [1, 2]", self_ok=True)
    assert ok(gym, "POST", "/api/learn/review/finish", {})["lessons"] == []
    assert ok(gym, "GET", "/api/learn")["reviews_due"] == 1


def test_lessons_are_locked_during_a_mock_round(gym):
    ok(gym, "POST", "/api/mock/start", {"track": "01_algorithms", "difficulty": "any", "n": 1, "minutes": 10})
    for method, path in (("GET", "/api/learn"), ("POST", "/api/learn/lesson/demo1/open"), ("POST", "/api/learn/review/start")):
        status, err = call(gym, method, path, None if method == "GET" else {})
        assert status == 400 and "mock" in err["error"].lower(), (path, status, err)
    assert ok(gym, "GET", "/api/today")["learn"]["total"] == 2, "the Today page still loads"
    ok(gym, "POST", "/api/mock/end", {})
    assert ok(gym, "GET", "/api/learn")["total"] == 2


def test_cli(gym):
    def run(*args):
        return subprocess.run([sys.executable, "gym.py", *args], cwd=gym["root"], env=gym["env"], capture_output=True, text=True, stdin=subprocess.DEVNULL)

    out = run("learn")
    assert out.returncode == 0 and "Demo module" in out.stdout and "demo1" in out.stdout and "Lesson reviews due: 1" in out.stdout, out.stdout + out.stderr
    out = run("learn", "demo1")
    assert out.returncode == 0 and "First demo lesson" in out.stdout and "ran 42" in out.stdout and "✓ Lesson done" in out.stdout, out.stdout + out.stderr
    assert "python gym.py start alg01" in out.stdout
    out = run("learn", "nope9")
    assert out.returncode == 1 and "No lesson" in out.stderr
    assert "ldemo01" not in run("list").stdout and "ldemo01" in run("list", "learn").stdout
    out = run("start", "ldemo01")
    assert "No clock here" in out.stdout and "python gym.py learn demo1" in out.stdout, out.stdout + out.stderr
    out = run("progress")
    assert "Lessons" in out.stdout and "2/2" in out.stdout and "Lesson exercises" not in out.stdout, out.stdout
    assert "Lesson reviews due: 1" in run("next").stdout
    assert run("learn", "--level", "new").returncode == 0
    assert ok(gym, "GET", "/api/learn")["level"] == "new"


def test_selfcheck_validates_lessons(gym):
    def selfcheck():
        return subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=gym["root"], env=gym["env"], capture_output=True, text=True)

    out = selfcheck()
    assert out.returncode == 0 and "3 exercises, 2 lessons, 0 problem(s)" in out.stdout, out.stdout + out.stderr
    broken = gym["root"] / "learn" / "01_demo" / "03_broken.md"
    broken.write_text(
        '+++\nid = "demo3"\ntitle = "Broken"\nminutes = 5\nrequires = ["demo9"]\nleads_to = ["ldemo01"]\nsummary = "s"\n+++\n\n'
        "```python\ndef broken(:\n```\n\n"
        "::: predict\n```python\nimport random\nprint(random.random())\n```\n:::\n\n"
        "::: predict\n```python\nprint(1 / 0)\n```\n:::\n\n"
        "::: predict\n```python\nimport warnings\nwarnings.warn('careful')\nprint(1)\n```\n:::\n\n"
        "::: quiz\nWhich?\n- [ ] a :: no\n- [ ] b\n:::\n\n"
        "::: arrange\n```python\nx = 1\nx = 1\nprint(x)\n```\n:::\n\n"
        "::: exercise ldemo02 write\n:::\n\n::: exercise alg01 write\n:::\n"
    )
    try:
        out = selfcheck()
        text = out.stdout
        assert out.returncode == 1, text
        for expected in (
            "requires unknown lesson 'demo9'",
            "leads_to must name gym exercises",
            "a ```python block is not valid Python",
            "the output changes between runs",
            "the code raises (ZeroDivisionError",
            "a warning is part of what it prints",
            "exactly one option must be marked",
            "every option needs text and feedback",
            "two lines are identical",
            "exercise ldemo02 is already used by lesson demo1",
            "alg01 is a gym exercise",
        ):
            assert expected in text, f"selfcheck should report {expected!r}:\n{text}"
    finally:
        broken.unlink()
    assert selfcheck().returncode == 0


# ----------------------------------------------------------------------------- phase 2: a second made-up course


def choice_block(kind: str, prompt: str, right: int = 0) -> str:
    """A quiz-shaped block with three options; option `right` is the correct one."""
    options = "\n".join(f"- [{'x' if i == right else ' '}] {prompt} option {i} :: feedback {i}" for i in range(3))
    return f"::: {kind}\n{prompt}?\n\n{options}\n:::\n"


def path_module(title: str, optional_for: str = "[]") -> str:
    return f'+++\ntitle = "{title}"\nsummary = "A module for the tooling tests."\noptional_for = {optional_for}\n+++\n\nAn introduction.\n'


def path_lesson(lesson_id: str, body: str = "") -> str:
    head = f'+++\nid = "{lesson_id}"\ntitle = "Lesson {lesson_id}"\nminutes = 5\nrequires = []\nsummary = "One question."\n+++\n\nSome teaching.\n\n'
    return head + body + choice_block("quiz", f"The question of {lesson_id}")


TRACE_BLOCK = """::: trace span=nums[lo..hi] mark=nums[mid] hide=target
Watch the range shrink.

```python
nums = [2, 3, 5, 8, 9]
target = 8
lo, hi = 0, len(nums) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] < target:
        lo = mid + 1  #? lo
    elif nums[mid] > target:
        hi = mid - 1
    else:
        break
print(mid)
```

Each round halves the range.
:::

"""

PREDICT_BLOCK = "::: predict\nWhat does this print?\n\n```python\nprint(2 + 3)\n```\n\nTwo plus three.\n:::\n"

PATH_FILES = {
    "learn/01_basics/README.md": path_module("Basics", '["standard", "refresh"]'),
    "learn/01_basics/01_stepping.md": path_lesson("pa1", TRACE_BLOCK),
    "learn/01_basics/placement.md": "Notes for authors.\n\n" + choice_block("quiz", "Basics one") + "\n" + PREDICT_BLOCK,
    "learn/02_alpha/README.md": path_module("Alpha"),
    "learn/02_alpha/01_one.md": path_lesson("pb1"),
    "learn/02_alpha/02_two.md": path_lesson("pb2"),
    "learn/02_alpha/placement.md": choice_block("quiz", "Alpha one") + "\n" + choice_block("quiz", "Alpha two"),
    "learn/02_alpha/patterns.md": "\n".join(choice_block(f"pattern {x}", f"Problem {n}") for n, x in enumerate(["pb1", "pb1", "pb2"])),
    "learn/03_beta/README.md": path_module("Beta"),
    "learn/03_beta/01_one.md": path_lesson("pc1"),
    "learn/03_beta/02_two.md": path_lesson("pc2"),
    "learn/03_beta/placement.md": choice_block("quiz", "Beta one") + "\n" + choice_block("quiz", "Beta two"),
    "learn/03_beta/patterns.md": choice_block("pattern pc2", "Problem beta"),
    "learn/04_gamma/README.md": path_module("Gamma"),
    "learn/04_gamma/01_one.md": path_lesson("pd1"),
    "learn/04_gamma/placement.md": choice_block("quiz", "Gamma one") + "\n" + choice_block("quiz", "Gamma two"),
}
PATH_MODULES = ["01_basics", "02_alpha", "03_beta", "04_gamma"]


def test_trace_and_pattern_blocks_parse(tmp_path):
    lesson = ls.parse_lesson(write_lesson(tmp_path, PATH_FILES["learn/01_basics/01_stepping.md"]))
    assert [b["kind"] for b in lesson.blocks] == ["md", "trace", "quiz"]
    trace = lesson.blocks[1]
    assert trace["prompt"] == "Watch the range shrink." and trace["explain"] == "Each round halves the range."
    assert "#? lo" in trace["code"], "the question markers stay in the source; the page gets the code without them"
    assert trace["options"] == {
        "spans": [{"seq": "nums", "from": "lo", "to": "hi", "inclusive": True}],
        "marks": {"nums": ["mid"]},
        "stack": [],
        "queue": [],
        "hide": ["target"],
        "heap": [],
        "calls": [],
        "show": [],
        "keep": [],
        **{name: [] for name in ls.DRAWINGS},
        **{name: {} for name in ("cells", "shade", "values", "labels")},
    }
    assert [b["kind"] for b in lesson.questions()] == ["quiz"], "a trace is practice: it never gates the lesson"
    half_open = ls.parse_lesson(write_lesson(tmp_path, PATH_FILES["learn/01_basics/01_stepping.md"].replace("nums[lo..hi] mark=nums[mid] hide=target", "nums[lo:hi] stack=st,undo queue=q")))
    assert half_open.blocks[1]["options"]["spans"][0]["inclusive"] is False
    assert (half_open.blocks[1]["options"]["stack"], half_open.blocks[1]["options"]["queue"]) == (["st", "undo"], ["q"])
    for bad in ("span=nums", "mark=mid", "colour=red", "span=nums[lo-hi]"):
        with pytest.raises(ls.LessonError) as err:
            ls.parse_lesson(write_lesson(tmp_path, PATH_FILES["learn/01_basics/01_stepping.md"].replace("span=nums[lo..hi]", bad)))
        assert "cannot read the option" in str(err.value), f"{bad}: {err.value}"
    with pytest.raises(ls.LessonError) as err:
        ls.parse_lesson(write_lesson(tmp_path, path_lesson("pa1") + "\n::: pattern\nWhich?\n- [x] a :: yes\n- [ ] b :: no\n- [ ] c :: no\n:::\n"))
    assert "'::: pattern <lesson id>'" in str(err.value)


def test_a_slow_first_pass_is_judged_against_its_own_target():
    slow = {"seconds": 25 * 60, "hints": 0}
    assert st.is_shaky(slow, 15), "25 minutes on a 15 minute target is more than 1.5 times over"
    assert not st.is_shaky({**slow, "target_factor": 2.0}, 15), "but not on a first pass that had 30 minutes"
    assert st.is_shaky({**slow, "target_factor": 2.0, "hints": 1}, 15), "a hint still makes the pass shaky"
    assert st.first_pass_factor({}) == 1.0 and st.first_pass_factor({"learn": {"level": "refresh"}}) == 1.0
    assert (st.first_pass_factor({"learn": {"level": "new"}}), st.first_pass_factor({"learn": {"level": "standard"}})) == (2.0, 1.5)


@pytest.fixture(scope="module")
def paths(tmp_path_factory):
    info, proc = start_gym(tmp_path_factory.mktemp("learn-paths"), PATH_FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def module_row(gym, module_id):
    return next(m for m in ok(gym, "GET", "/api/learn")["modules"] if m["id"] == module_id)


def place(gym, item, **payload):
    return ok(gym, "POST", "/api/learn/placement/answer", {"module": item["module"]["id"], "key": item["block"]["key"], **payload})


def test_placement_check_stops_early_and_proposes_full_lessons(paths):
    course = ok(paths, "GET", "/api/learn")
    assert course["placement"] == {"questions": 8, "taken": None, "applied": None} and course["problems"] == []
    assert [m["plan"] for m in course["modules"]] == [None] * 4
    view = ok(paths, "GET", "/api/learn/placement")
    assert view["taken"] is None and [m["id"] for m in view["modules"]] == PATH_MODULES
    assert all((m["total"], m["answered"], m["proposed"]) == (2, 0, "study") for m in view["modules"])

    items = ok(paths, "POST", "/api/learn/placement/start", {})["items"]
    assert [x["module"]["id"] for x in items] == [m for m in PATH_MODULES for _ in range(2)], "course order, module by module"
    assert [x["block"]["kind"] for x in items[:2]] == ["quiz", "predict"]
    assert all("answer_index" not in x["block"] and "expected" not in x["block"] for x in items), "no answers before an answer"
    assert items[0]["block"]["options"] == [f"Basics one option {i}" for i in range(3)]

    wrong = place(paths, items[0], choice=1)
    assert (wrong["correct"], wrong["resolved"], wrong["answer_index"], wrong["enough"]) == (False, True, 0, False), "one try, then the answer"
    assert wrong["feedback"] == ["feedback 0", "feedback 1", "feedback 2"]
    assert place(paths, items[0], choice=0)["correct"] is True, "a second answer is graded for the learner..."
    unknown = place(paths, items[1], dont_know=True)
    assert (unknown["correct"], unknown["expected"], unknown["enough"]) == (False, "5", False), "'I do not know yet' shows the answer"
    assert place(paths, items[2], choice=2)["enough"] is False, "module two is not finished yet"
    assert place(paths, items[3], choice=1)["enough"] is True, "two modules in a row with nothing right: stop asking"
    assert call(paths, "POST", "/api/learn/placement/answer", {"module": "02_alpha", "key": "nope", "choice": 0})[0] == 400

    result = ok(paths, "POST", "/api/learn/placement/finish", {})
    assert [(m["right"], m["answered"]) for m in result["modules"]] == [(0, 2), (0, 2), (0, 0), (0, 0)], "...but only the first one counts"
    assert [m["proposed"] for m in result["modules"]] == ["study"] * 4 and [m["mode"] for m in result["modules"]] == ["study"] * 4
    assert result["level"] == "new", "the optional beginner module needs study, so start there"
    assert result["taken"] and result["applied"] is None
    course = ok(paths, "GET", "/api/learn")
    assert course["placement"]["taken"] and course["level"] is None, "finishing the check changes nothing by itself"
    assert all(x["status"] == "new" for m in course["modules"] for x in m["lessons"])


def test_placement_plan_skips_checks_and_can_be_undone(paths):
    ok(paths, "POST", "/api/learn/lesson/pc1/open", {})  # a lesson that was started is never skipped by a plan
    items = ok(paths, "POST", "/api/learn/placement/start", {})["items"]
    answers = [{"choice": 0}, {"answer": "5"}, {"choice": 0}, {"choice": 1}, {"choice": 0}, {"choice": 0}, {"dont_know": True}, {"dont_know": True}]
    replies = [place(paths, item, **payload) for item, payload in zip(items, answers)]
    assert [r["correct"] for r in replies] == [True, True, True, False, True, True, False, False]
    assert not any(r["enough"] for r in replies)
    result = ok(paths, "POST", "/api/learn/placement/finish", {})
    assert [(m["right"], m["proposed"]) for m in result["modules"]] == [(2, "skip"), (1, "check"), (2, "skip"), (0, "study")]
    assert result["level"] == "refresh", "two of the three main modules are known"

    plan = {m["id"]: m["proposed"] for m in result["modules"]}
    assert call(paths, "POST", "/api/learn/placement/apply", {"plan": {**plan, "02_alpha": "nap"}, "level": "standard"})[0] == 400
    assert call(paths, "POST", "/api/learn/placement/apply", {"plan": plan, "level": "expert"})[0] == 400
    course = ok(paths, "POST", "/api/learn/placement/apply", {"plan": plan, "level": "standard"})  # the learner overrides the level
    assert course["level"] == "standard" and course["placement"]["applied"]
    assert [m["plan"] for m in course["modules"]] == ["skip", "check", "skip", None]
    status = {x["id"]: x["status"] for m in course["modules"] for x in m["lessons"]}
    assert status == {"pa1": "skipped", "pb1": "new", "pb2": "new", "pc1": "learning", "pc2": "skipped", "pd1": "new"}
    assert ok(paths, "POST", "/api/learn/lesson/pb1/open", {})["mode"] == "check", "check first comes from the plan, whatever the level"
    assert ok(paths, "POST", "/api/learn/lesson/pd1/open", {})["mode"] == "lesson"
    assert ok(paths, "POST", "/api/learn/lesson/pa1/open", {})["mode"] == "lesson", "a skipped lesson stays one click away"
    view = ok(paths, "GET", "/api/learn/placement")
    assert view["applied"] and view["current_level"] == "standard" and [m["mode"] for m in view["modules"]] == ["skip", "check", "skip", "study"]

    ok(paths, "POST", "/api/learn/lesson/pb2/skip", {"skipped": True})  # skipped by hand, not by the plan
    course = ok(paths, "POST", "/api/learn/placement/apply", {"plan": {**plan, "01_basics": "study", "02_alpha": "study"}, "level": "standard"})
    status = {x["id"]: x["status"] for m in course["modules"] for x in m["lessons"]}
    assert status["pa1"] != "skipped", "a skip made by the plan is undone when the plan changes"
    assert (status["pb2"], status["pc2"]) == ("skipped", "skipped"), "a skip made by hand is kept"
    assert [m["plan"] for m in course["modules"]] == [None, None, "skip", None]
    assert ok(paths, "POST", "/api/learn/lesson/pb1/open", {})["mode"] == "lesson"
    ok(paths, "POST", "/api/learn/lesson/pb2/skip", {"skipped": False})


def test_pattern_practice_mixes_the_lessons_behind_you(paths):
    patterns = ok(paths, "GET", "/api/learn")["patterns"]
    assert patterns == {"ready": False, "unlocked": 1, "new": 1, "missed": 0, "suggest": False}, "one skipped lesson is not enough to mix"
    assert ok(paths, "POST", "/api/learn/patterns/start", {})["items"] == []

    view = ok(paths, "POST", "/api/learn/lesson/pb1/open", {})
    assert answer(paths, "pb1", block_of(view, "quiz"), choice=0)["correct"]
    assert lesson_row(paths, "pb1")["status"] == "done"
    patterns = ok(paths, "GET", "/api/learn")["patterns"]
    assert patterns == {"ready": True, "unlocked": 3, "new": 3, "missed": 0, "suggest": True}
    assert ok(paths, "GET", "/api/today")["learn"]["patterns"]["suggest"] is True

    items = ok(paths, "POST", "/api/learn/patterns/start", {})["items"]
    assert len(items) == 3 and all(x["block"]["kind"] == "pattern" for x in items)
    assert all("lesson" not in x["block"] and "answer_index" not in x["block"] for x in items), "the lesson's title would give the answer away"
    replies = [ok(paths, "POST", "/api/learn/patterns/answer", {"key": x["block"]["key"], "choice": 1 if n == 0 else 0}) for n, x in enumerate(items)]
    assert [r["correct"] for r in replies] == [False, True, True]
    assert [r["lesson"]["id"] for r in replies] == ["pb1", "pc2", "pb1"], "two items of one lesson are kept apart"
    assert replies[0]["lesson"]["title"] == "Lesson pb1" and replies[0]["answer_index"] == 0 and len(replies[0]["feedback"]) == 3
    patterns = ok(paths, "GET", "/api/learn")["patterns"]
    assert patterns == {"ready": True, "unlocked": 3, "new": 0, "missed": 1, "suggest": False}, "one missed item alone does not ask for a round"
    record = json.loads((paths["root"] / ".gym" / "state.json").read_text())["learn"]["patterns"]
    missed = record[items[0]["block"]["key"]]
    assert (missed["seen"], missed["right"], missed["last_ok"]) == (1, 0, False)
    assert len(ok(paths, "POST", "/api/learn/patterns/start", {})["items"]) == 3, "another round is always possible"
    assert ok(paths, "POST", "/api/learn/patterns/answer", {"key": items[0]["block"]["key"], "choice": 0})["correct"]
    assert ok(paths, "GET", "/api/learn")["patterns"]["missed"] == 0
    assert call(paths, "POST", "/api/learn/patterns/answer", {"key": "nope", "choice": 0})[0] == 400
    assert lesson_row(paths, "pb1")["progress"]["questions"] == {"done": 1, "total": 1}, "pattern items are not lesson questions"


def test_step_through_routes(paths):
    view = ok(paths, "POST", "/api/learn/lesson/pa1/open", {"mode": "lesson"})
    block = block_of(view, "trace")
    assert set(block) == {"kind", "key", "prompt", "code", "explain", "asks"} and block["asks"] == 1
    assert "#?" not in block["code"] and block["code"].splitlines()[6] == "        lo = mid + 1"
    assert view["progress"]["questions"]["total"] == 1, "the trace is not one of the lesson's questions"

    t = ok(paths, "POST", "/api/learn/trace", {"lesson": "pa1", "key": block["key"]})
    assert t["spans"] == [{"seq": "nums", "from": "lo", "to": "hi", "inclusive": True}]
    assert (t["pointers"], t["hide"], t["stack"], t["queue"], t["output"]) == ({"nums": ["mid"]}, ["target"], [], [], "3\n")
    steps = t["steps"]
    assert steps[0]["note"].startswith("The program starts") and steps[-1]["event"] == "end"
    stops = [k for k, s in enumerate(steps) if "ask" in s]
    assert len(stops) == 1 and steps[stops[0]]["ask"] == {"expr": "lo"} and steps[stops[0]]["line"] == 7, "the answer stays on the server"
    assert steps[stops[0] + 1]["note"] == "Line 7 ran: `lo` changed from 0 to 3."

    def check(**payload):
        return call(paths, "POST", "/api/learn/trace/check", {"lesson": "pa1", "key": block["key"], **payload})

    assert check(step=stops[0], answer="2")[1] == {"expr": "lo", "text": "3", "correct": False}
    assert check(step=stops[0], answer=" 3 ")[1] == {"expr": "lo", "text": "3", "correct": True}
    assert check(step=stops[0], reveal=True)[1] == {"expr": "lo", "text": "3", "correct": False}
    for bad in ({"step": stops[0], "answer": ""}, {"step": 0, "answer": "3"}, {"step": 999, "answer": "3"}, {"step": "7", "answer": "3"}):
        status, err = check(**bad)
        assert status == 400 and err["error"], (bad, status, err)
    assert call(paths, "POST", "/api/learn/trace", {"lesson": "pa1", "key": "nope"})[0] == 400
    assert call(paths, "POST", "/api/learn/trace", {"lesson": "pa1", "key": block_of(view, "quiz")["key"]})[0] == 400
    assert lesson_row(paths, "pa1")["progress"]["questions"]["done"] == 0, "stepping through records nothing"
    check_first = ok(paths, "POST", "/api/learn/lesson/pa1/open", {"mode": "check"})
    assert [b["kind"] for b in check_first["blocks"]] == ["quiz"], "the check-first view has the questions only"


def test_first_pass_target_follows_the_level(paths):
    def detail():
        return ok(paths, "GET", "/api/exercise/alg01")

    minutes = detail()["minutes"]
    assert detail()["first_pass_minutes"] == math.ceil(minutes * 1.5), "level 'standard' from the placement plan"
    ok(paths, "POST", "/api/learn/level", {"level": "refresh"})
    assert detail()["first_pass_minutes"] is None
    ok(paths, "POST", "/api/learn/level", {"level": "new"})
    assert detail()["first_pass_minutes"] == 2 * minutes

    d = detail()
    solution = (paths["root"] / "solutions" / ALG01).read_text()
    ok(paths, "PUT", "/api/exercise/alg01/code", {"code": solution, "base": d["hash"]})
    ok(paths, "POST", "/api/exercise/alg01/start", {})
    slow = int(minutes * 60 * 1.7)  # over 1.5 times the printed target, inside 1.5 times the first-pass target
    edit_state(paths, lambda s: s["exercises"]["alg01"].update(started=(datetime.now() - timedelta(seconds=slow)).isoformat()))
    run = ok(paths, "POST", "/api/exercise/alg01/test")
    assert run["ok"] and run["record"]["first_pass_minutes"] == 2 * minutes and run["record"]["target_minutes"] == minutes
    assert run["record"]["seconds"] >= slow - 2, "the clock is kept in whole seconds"
    entry = json.loads((paths["root"] / ".gym" / "state.json").read_text())["exercises"]["alg01"]["passes"][-1]
    assert entry["target_factor"] == 2.0 and not st.is_shaky(entry, minutes), "slow for a redo, fine for a first pass"
    due = datetime.fromisoformat(run["record"]["due"])
    assert due - datetime.now() > timedelta(days=st.SHAKY_REVIEW_DAYS), "so the redo is spaced like a clean pass"
    assert detail()["first_pass_minutes"] is None, "redos use the printed target"


def test_placement_and_patterns_are_locked_during_a_mock_round(paths):
    ok(paths, "POST", "/api/mock/start", {"track": "01_algorithms", "difficulty": "any", "n": 1, "minutes": 10})
    for method, path in (("GET", "/api/learn/placement"), ("POST", "/api/learn/placement/start"), ("POST", "/api/learn/patterns/start")):
        status, err = call(paths, method, path, None if method == "GET" else {})
        assert status == 400 and "mock" in err["error"].lower(), (path, status, err)
    ok(paths, "POST", "/api/mock/end", {})


def test_cli_steps_placement_and_patterns(paths):
    def run(*args):
        return subprocess.run([sys.executable, "gym.py", *args], cwd=paths["root"], env={**paths["env"], "NO_COLOR": "1"}, capture_output=True, text=True, stdin=subprocess.DEVNULL)

    out = run("learn")
    assert out.returncode == 0 and "(skipped by your plan)" in out.stdout, out.stdout + out.stderr
    out = run("learn", "pa1", "--full")
    assert out.returncode == 0 and "Step through" in out.stdout and "it stops 1 time for a prediction" in out.stdout, out.stdout + out.stderr
    assert "Line 7 ran: lo changed from 0 to 3." in out.stdout and "? Line 7 runs next: what will lo be after it?" in out.stdout
    assert "#?" not in out.stdout and "Each round halves the range." in out.stdout
    out = run("learn", "pa1", "--steps")
    assert out.returncode == 0 and "What will `lo` be after it?  ->  3" in out.stdout, out.stdout + out.stderr
    assert "no '::: trace' or '::: hand' block" in run("learn", "pb1", "--steps").stdout
    out = run("learn", "--placement")
    assert out.returncode == 0 and "8 short questions" in out.stdout and "Run it in a terminal" in out.stdout, out.stdout + out.stderr
    out = run("learn", "--patterns")
    assert out.returncode == 0 and "3 problem(s) are ready" in out.stdout, out.stdout + out.stderr
    assert ok(paths, "GET", "/api/learn")["placement"]["applied"], "asking from a pipe changes nothing"
    out = run("start", "alg01")
    assert "first pass:" not in out.stdout, "alg01 was passed: its redo uses the printed target"


def test_selfcheck_validates_traces_and_module_files(paths):
    def selfcheck():
        return subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=paths["root"], env=paths["env"], capture_output=True, text=True)

    def findings(out):
        return sorted(line.strip() for line in out.stdout.splitlines() if line.strip().startswith(("warn", "FAIL")))

    # The made-up lessons are shorter than a real lesson may be, and selfcheck says so; what matters here is that
    # it finds nothing wrong with their step-through block or with the modules' placement and pattern files.
    base = selfcheck()
    assert "6 lessons" in base.stdout, base.stdout + base.stderr
    assert all("needs at least two questions" in x or "no 'write' exercise" in x for x in findings(base)), base.stdout
    root = paths["root"] / "learn"
    broken = root / "04_gamma" / "02_broken.md"
    trace = "::: trace {options}\n```python\n{code}\n```\n:::\n\n"
    broken.write_text(
        '+++\nid = "pd2"\ntitle = "Broken"\nminutes = 5\nrequires = []\nsummary = "s"\n+++\n\n'
        + trace.format(options="", code="x = 1\nif x > 5:\n    x = 0  #? x\nprint(x)")
        + trace.format(options="", code="x = 1\nprint(1 / 0)")
        + trace.format(options="span=nums[a..b] stack=st", code="nums = [1, 2]\na = 0\nprint(nums[a])")
        + trace.format(options="", code="x = 1")
        + trace.format(options="", code="seen = set('hello world')\nfirst = list(seen)[0]  #? first\nprint(first)")
        + trace.format(options="", code="total = 0\nfor i in range(60):\n    total += i\nprint(total)")
        + trace.format(options="", code="x = [0] * 30  #? x\ny = 1  #? z\nprint(x)")
        + choice_block("pattern pd1", "Misplaced")
        + choice_block("quiz", "The question of pd2")
    )
    placement = root / "04_gamma" / "placement.md"
    patterns = root / "04_gamma" / "patterns.md"
    kept = placement.read_text()
    placement.write_text(kept + "\n" + choice_block("quiz", "Gamma three") + "\n" + choice_block("quiz", "Gamma four") + "\n::: explain\nWhy?\n---\nBecause.\n:::\n")
    patterns.write_text(choice_block("pattern pb1", "Wrong module") + "\n::: pattern pd1\nOnly two options?\n- [x] a :: yes\n- [ ] b :: no\n:::\n")
    try:
        out = selfcheck()
        text = out.stdout
        assert out.returncode == 1, text
        for expected in (
            "line 3 ('#? x') never runs, so its question is never asked",
            "the code raises (ZeroDivisionError",
            "an option names `b`, which is never a variable of this program",
            "an option names `st`, which is never a variable of this program",
            "has 2 step(s); there is nothing to step through",
            "the steps change between runs",
            "keep a trace within 90",
            "ask for something short to type",
            "'#? z' cannot be answered (NameError",
            "'::: pattern' blocks belong in the module's patterns.md, not in a lesson",
            "learn/04_gamma/placement.md: has 4 questions; the placement check takes at most 3 per module",
            "only '::: quiz' and '::: predict' blocks belong in this file, found '::: explain'",
            "'pb1' is not a lesson of this module",
            "needs at least three options",
        ):
            assert expected in text, f"selfcheck should report {expected!r}:\n{text}"
    finally:
        broken.unlink()
        patterns.unlink()
        placement.write_text(kept)
    assert findings(selfcheck()) == findings(base)
    placement.unlink()
    try:
        assert "warn  learn/04_gamma/placement.md: no questions for the placement check" in selfcheck().stdout
    finally:
        placement.write_text(kept)


# ----------------------------------------------------------------------------- by-hand exercises and labs

TREE_CLASS = """class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
"""

NODE_CLASS = """class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next
"""

HAND_PICK = f"""::: hand show=root,order
Click the nodes in the order an in-order walk visits them.

```python
{TREE_CLASS}
root = TreeNode(8, TreeNode(3, TreeNode(1)), TreeNode(10))
order = []

def walk(node):
    if node is None:
        return
    walk(node.left)
    order.append(node.val)  #! pick node
    walk(node.right)

walk(root)
```

Left subtree, node, right subtree.
:::

"""

HAND_SWAP = """::: hand show=h heap=h mark=h[i]
Sift the 9 down.

```python
h = [9, 2, 3, 4]
i = 0
while 2 * i + 1 < len(h):
    c = 2 * i + 1
    if c + 1 < len(h) and h[c + 1] < h[c]:
        c += 1
    if h[i] <= h[c]:
        break
    h[i], h[c] = h[c], h[i]  #! swap h[i], h[c]
    i = c
```

Two swaps.
:::

"""

HAND_LINK = f"""::: hand show=head keep=nodes
Reverse the list, one arrow at a time.

```python
{NODE_CLASS}
head = ListNode(1, ListNode(2, ListNode(3)))
nodes = [head, head.next, head.next.next]
prev, cur = None, head
while cur:
    nxt = cur.next
    cur.next = prev  #! link cur -> prev
    prev, cur = cur, nxt
```

Three arrows.
:::

"""

TRACE_CALLS = f"""::: trace calls=size heap=h
Count the nodes.

```python
{TREE_CLASS}
root = TreeNode(8, TreeNode(3), TreeNode(10))
h = [1, 5, 3]

def size(node):
    if node is None:
        return 0
    return size(node.left) + 1 + size(node.right)

print(size(root))
```

One call per node and per missing child.
:::

"""

LAB_LESSON = (
    '+++\nid = "sh2"\ntitle = "Lab: build a counter"\nminutes = 15\nkind = "lab"\nrequires = []\nsummary = "A lab with three steps."\n+++\n\n'
    "Build it in three steps.\n\n::: exercise lshape01 build\nWork through the steps in order.\n:::\n\n"
) + choice_block("quiz", "The question of sh2")

LAB_SOLUTION = '''"""lshape01 · Build a Counter  (easy · 10 min)

Problem
-------
A counter, in three steps.
"""

from __future__ import annotations

STEPS = [
    "`add` counts one more of a value and `count` reports it",
    "`total` is the number of values added",
    "`remove` takes one away again",
]

# >>> HIDE
HINTS = ["A dict."]
# <<< HIDE


class Counter:
    def __init__(self) -> None:
        self.counts: dict[str, int] = {}

    def add(self, x: str) -> None:
        # >>> SOLUTION
        self.counts[x] = self.counts.get(x, 0) + 1
        # <<< SOLUTION

    def count(self, x: str) -> int:
        # >>> SOLUTION
        return self.counts.get(x, 0)
        # <<< SOLUTION

    def total(self) -> int:
        # >>> SOLUTION
        return sum(self.counts.values())
        # <<< SOLUTION

    def remove(self, x: str) -> None:
        # >>> SOLUTION
        self.counts[x] -= 1
        # <<< SOLUTION
'''

LAB_TESTS = '''from gymlib.loader import load_for

m = load_for(__file__)


def filled():
    c = m.Counter()
    for x in "abca":
        c.add(x)
    return c


def test_step1_add_and_count():
    assert filled().count("a") == 2


def test_step1_count_of_a_missing_value():
    assert filled().count("z") == 0


def test_step2_total():
    assert filled().total() == 4


def test_step3_remove():
    c = filled()
    c.remove("a")
    assert (c.count("a"), c.total()) == (1, 3)
'''

SHAPE_FILES = {
    "learn/01_shapes/README.md": path_module("Shapes"),
    "learn/01_shapes/01_by_hand.md": path_lesson("sh1", HAND_PICK + HAND_SWAP + HAND_LINK + TRACE_CALLS),
    "learn/01_shapes/02_lab.md": LAB_LESSON,
    "solutions/learn/01_shapes/lshape01_counter.py": LAB_SOLUTION,
    "tests/learn/01_shapes/test_lshape01_counter.py": LAB_TESTS,
}


@pytest.fixture(scope="module")
def shapes(tmp_path_factory):
    info, proc = start_gym(tmp_path_factory.mktemp("learn-shapes"), SHAPE_FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def test_hand_blocks_and_labs_parse(tmp_path):
    lesson = ls.parse_lesson(write_lesson(tmp_path, SHAPE_FILES["learn/01_shapes/01_by_hand.md"]))
    assert [b["kind"] for b in lesson.blocks] == ["md", "hand", "hand", "hand", "trace", "quiz"]
    pick, swap, link, trace = lesson.blocks[1:5]
    assert pick["prompt"].startswith("Click the nodes") and pick["explain"] == "Left subtree, node, right subtree."
    assert "#! pick node" in pick["code"], "the moves stay in the source"
    assert (pick["options"]["show"], pick["options"]["keep"], pick["options"]["hide"]) == (["root", "order"], [], [])
    assert (swap["options"]["heap"], swap["options"]["marks"], link["options"]["keep"]) == (["h"], {"h": ["i"]}, ["nodes"])
    assert (trace["options"]["calls"], trace["options"]["heap"], trace["options"]["show"]) == (["size"], ["h"], [])
    assert [b["kind"] for b in lesson.graded()] == ["hand", "hand", "hand", "quiz"], "a by-hand exercise gates the lesson"
    assert [b["kind"] for b in lesson.questions()] == ["quiz"], "but it does not come back in reviews"
    assert len({b["key"] for b in lesson.graded()}) == 4

    lab = ls.parse_lesson(write_lesson(tmp_path, LAB_LESSON))
    assert lab.kind == "lab" and lesson.kind == "lesson"
    assert [(b["id"], b["role"]) for b in lab.required()] == [("lshape01", "build")]
    for text, message in (
        (LAB_LESSON.replace('kind = "lab"', 'kind = "essay"'), "kind"),
        (SHAPE_FILES["learn/01_shapes/01_by_hand.md"].replace("show=h heap=h", "hide=h heap=h"), "cannot read the option"),
        (SHAPE_FILES["learn/01_shapes/01_by_hand.md"].replace("calls=size heap=h", "show=h"), "cannot read the option"),
    ):
        with pytest.raises(ls.LessonError) as err:
            ls.parse_lesson(write_lesson(tmp_path, text))
        assert message in str(err.value), f"{message}: {err.value}"


def hand(gym, block, **payload):
    return call(gym, "POST", "/api/learn/hand/move", {"lesson": "sh1", "key": block["key"], **payload})


def hand_blocks(gym):
    view = ok(gym, "POST", "/api/learn/lesson/sh1/open", {"mode": "lesson"})
    return view, [b for b in view["blocks"] if b["kind"] == "hand"]


def test_by_hand_moves_are_checked_one_at_a_time(shapes):
    view, (pick, swap, link) = hand_blocks(shapes)
    assert set(pick) == {"kind", "key", "state", "prompt", "verb"}, "the program and its moves stay on the server"
    assert (pick["verb"], swap["verb"], link["verb"], pick["state"]) == ("pick", "swap", "link", None)
    assert view["progress"]["questions"] == {"done": 0, "total": 4}, "three by-hand exercises and the quiz"
    assert hand(shapes, pick, n=0, targets=[{"obj": 4}])[0] == 400, "a move needs a started run"

    first = ok(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": pick["key"]})["view"]
    assert (first["n"], first["text"]) == (0, ["root: 8 (3 (1, -), 10)", "order = []"])
    assert [name for name, _ in first["vars"]] == ["root", "order"] and sorted(first["objs"]) == ["1", "2", "3", "4"]
    by_value = {o["v"]: int(k) for k, o in first["objs"].items()}

    assert hand(shapes, pick, n=0, targets=[{"obj": by_value["8"]}])[1] == {
        "correct": False, "tries": 1, "message": "Not that one. Say to yourself what the next step has to do, then try again.",
    }  # fmt: skip
    assert hand(shapes, pick, n=0, done=True)[1]["message"].startswith("There is more to do")
    for bad in ([], [{"cell": ["order", 0]}], [{"none": True}], "1", [{"obj": by_value["1"]}, {"obj": by_value["3"]}]):
        status, r = hand(shapes, pick, n=0, targets=bad)
        assert status == 200 and r["correct"] is False, (bad, r)
    status, r = hand(shapes, pick, n=0, targets=[{"obj": by_value["1"]}])
    assert status == 200 and (r["correct"], r["revealed"], r["move"]) == (True, False, [{"obj": by_value["1"]}])
    assert (r["view"]["n"], r["view"]["text"][1]) == (1, "order = [1]"), "the next drawing shows the move's result"
    assert hand(shapes, pick, n=0, targets=[{"obj": by_value["3"]}])[0] == 400, "a move for an earlier drawing is refused"
    r = hand(shapes, pick, n=1, reveal=True)[1]
    assert (r["correct"], r["revealed"], r["move"]) == (False, True, [{"obj": by_value["3"]}])
    for n, value in ((2, "8"), (3, "10")):
        assert hand(shapes, pick, n=n, targets=[{"obj": by_value[value]}])[1]["correct"] is True
    assert hand(shapes, pick, n=4, targets=[{"obj": by_value["8"]}])[1] == {"correct": False, "message": "Nothing is left to do: finish with Done."}
    assert lesson_row(shapes, "sh1")["progress"]["questions"]["done"] == 0, "nothing is recorded before Done"
    r = hand(shapes, pick, n=4, done=True)[1]
    assert (r["finished"], r["correct"], r["misses"], r["moves"]) == (True, False, 9, 4), "wrong moves, Done too early and a revealed move all count"
    assert r["state"]["ok"] is True and r["state"]["first_ok"] is False and r["explain"] == "Left subtree, node, right subtree."
    assert r["lesson"]["progress"]["questions"]["done"] == 1 and r["just_done"] is False

    # a second run without a wrong move does not rewrite the first result
    ok(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": pick["key"]})
    for n, value in enumerate(("1", "3", "8", "10")):
        assert hand(shapes, pick, n=n, targets=[{"obj": by_value[value]}])[1]["correct"] is True
    r = hand(shapes, pick, n=4, done=True)[1]
    assert (r["correct"], r["misses"], r["state"]["first_ok"]) == (True, 0, False)
    resolved = hand_blocks(shapes)[1][0]
    assert resolved["state"]["ok"] and resolved["explain"] == "Left subtree, node, right subtree.", "the explanation comes with the result"


def test_by_hand_swaps_and_links(shapes):
    _, (_, swap, link) = hand_blocks(shapes)
    first = ok(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": swap["key"]})["view"]
    assert (first["text"], first["heap"], first["pointers"], first["objs"]) == (["h = [9, 2, 3, 4]"], ["h"], {"h": ["i"]}, {})
    assert first["ints"] == {"i": 0} and [name for name, _ in first["vars"]] == ["h"], "a marker is drawn without showing its variable"
    assert hand(shapes, swap, n=0, targets=[{"cell": ["h", 0]}, {"cell": ["h", 2]}])[1]["correct"] is False
    assert hand(shapes, swap, n=0, targets=[{"cell": ["h", 0]}])[1]["correct"] is False
    r = hand(shapes, swap, n=0, targets=[{"cell": ["h", 1]}, {"cell": ["h", 0]}])[1]
    assert r["correct"] is True and r["view"]["text"] == ["h = [2, 9, 3, 4]"], "the two of a swap may be clicked in either order"
    assert r["view"]["ints"] == {"i": 1}, "the marker follows the program"
    assert hand(shapes, swap, n=1, targets=[{"cell": ["h", 1]}, {"cell": ["h", 3]}])[1]["view"]["text"] == ["h = [2, 4, 3, 9]"]
    r = hand(shapes, swap, n=2, done=True)[1]
    assert (r["finished"], r["misses"], r["state"]["first_ok"]) == (True, 2, False)

    first = ok(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": link["key"]})["view"]
    assert first["text"] == ["head: 1 -> 2 -> 3 -> None"] and [name for name, _ in first["vars"]] == ["head"]
    by_value = {o["v"]: int(k) for k, o in first["objs"].items()}
    assert hand(shapes, link, n=0, targets=[{"none": True}, {"obj": by_value["1"]}])[1]["correct"] is False, "the order of a link matters"
    assert lesson_row(shapes, "sh1")["progress"]["questions"]["done"] == 2
    ok(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": link["key"]})  # start again: the miss is forgotten
    r = hand(shapes, link, n=0, targets=[{"obj": by_value["1"]}, {"none": True}])[1]
    assert r["correct"] is True and r["view"]["text"] == ["head: 1 -> None", "cut off: 2 -> 3 -> None"]
    assert sorted(r["view"]["objs"]) == ["1", "2", "3"], "keep= holds the cut-off nodes in the drawing"
    assert hand(shapes, link, n=1, targets=[{"obj": by_value["2"]}, {"obj": by_value["1"]}])[1]["correct"] is True
    assert hand(shapes, link, n=2, targets=[{"obj": by_value["3"]}, {"obj": by_value["2"]}])[1]["correct"] is True
    r = hand(shapes, link, n=3, done=True)[1]
    assert (r["correct"], r["state"]["first_ok"], r["just_done"]) == (True, True, False)

    view = ok(shapes, "POST", "/api/learn/lesson/sh1/open", {"mode": "check"})
    assert [b["kind"] for b in view["blocks"]] == ["hand", "hand", "hand", "quiz"], "the check-first view keeps the by-hand exercises"
    quiz = block_of(view, "quiz")
    r = answer(shapes, "sh1", quiz, choice=quiz["options"].index("The question of sh1 option 0"))
    assert r["lesson"]["status"] == "done" and r["just_done"] is True, "three by-hand exercises and the quiz finish the lesson"
    assert call(shapes, "POST", "/api/learn/hand", {"lesson": "sh1", "key": quiz["key"]})[0] == 400


def test_trace_draws_calls_and_a_heap(shapes):
    view = ok(shapes, "POST", "/api/learn/lesson/sh1/open", {"mode": "lesson"})
    t = ok(shapes, "POST", "/api/learn/trace", {"lesson": "sh1", "key": block_of(view, "trace")["key"]})
    assert t["heap"] == ["h"] and t["output"] == "3\n"
    assert [(c["args"], c["ret"]) for c in t["calls"]] == [("8", "3"), ("3", "1"), ("None", "0"), ("None", "0"), ("10", "1"), ("None", "0"), ("None", "0")]
    assert [c["parent"] for c in t["calls"]] == [None, 2, 3, 3, 2, 6, 6]
    step = next(s for s in t["steps"] if "objs" in s)
    assert [o["r"] for o in step["objs"].values()] == ["TreeNode(8)", "TreeNode(3)", "TreeNode(10)"]
    assert "calls" not in block_of(view, "trace"), "the page asks for the steps when the learner starts"


def test_a_lab_reports_its_steps(shapes):
    row = lesson_row(shapes, "sh2")
    assert (row["kind"], lesson_row(shapes, "sh1")["kind"]) == ("lab", "lesson")
    assert row["progress"] == {"questions": {"done": 0, "total": 1}, "exercises": {"done": 0, "total": 1}}
    view = ok(shapes, "POST", "/api/learn/lesson/sh2/open", {"mode": "lesson"})
    block = block_of(view, "exercise")
    assert block["role"] == "build" and [(x["n"], x["outcome"]) for x in block["steps"]] == [(1, None), (2, None), (3, None)]
    assert block["steps"][0]["title"] == "`add` counts one more of a value and `count` reports it"

    d = ok(shapes, "GET", "/api/exercise/lshape01")
    assert d["lesson"]["role"] == "build" and len(d["lab_steps"]) == 3 and "STEPS = [" in d["code"], "the steps are part of the stub"
    todo = "        # TODO: your code here\n        raise NotImplementedError\n"
    parts = d["code"].split(todo)
    assert len(parts) == 5, d["code"]
    bodies = [
        "        self.counts[x] = self.counts.get(x, 0) + 1\n",
        "        return self.counts.get(x, 0)\n",
        "        return sum(self.counts.values())\n",
        "        self.counts[x] -= 1\n",
    ]

    def run_with(done: int):
        current = ok(shapes, "GET", "/api/exercise/lshape01")
        code = "".join(part + (bodies[k] if k < done else todo) for k, part in enumerate(parts[:4])) + parts[4]
        ok(shapes, "PUT", "/api/exercise/lshape01/code", {"code": code, "base": current["hash"]})
        return ok(shapes, "POST", "/api/exercise/lshape01/test")

    run = run_with(2)
    assert run["ok"] is False and [x["outcome"] for x in run["steps"]] == ["pass", "fail", "fail"], "a step passes when all its tests do"
    run = run_with(3)
    assert [x["outcome"] for x in run["steps"]] == ["pass", "pass", "fail"]
    assert [x["outcome"] for x in ok(shapes, "GET", "/api/exercise/lshape01")["lab_steps"]] == ["pass", "pass", "fail"]
    view = ok(shapes, "POST", "/api/learn/lesson/sh2/open", {"mode": "lesson"})
    assert [x["outcome"] for x in block_of(view, "exercise")["steps"]] == ["pass", "pass", "fail"]
    quiz = block_of(view, "quiz")
    answer(shapes, "sh2", quiz, choice=quiz["options"].index("The question of sh2 option 0"))
    assert lesson_row(shapes, "sh2")["status"] == "learning", "the lab is not built yet"
    run = run_with(4)
    assert run["ok"] is True and [x["outcome"] for x in run["steps"]] == ["pass", "pass", "pass"]
    assert lesson_row(shapes, "sh2")["status"] == "done", "the build exercise finishes the lab"
    assert not ok(shapes, "POST", "/api/exercise/alg01/test").get("steps"), "only a lab's exercise has steps"


def test_cli_prints_moves_and_lab_steps(shapes):
    def run(*args):
        env = {**shapes["env"], "NO_COLOR": "1"}
        return subprocess.run([sys.executable, "gym.py", *args], cwd=shapes["root"], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)

    out = run("learn")
    assert out.returncode == 0 and "[lab]" in out.stdout, out.stdout + out.stderr
    out = run("learn", "sh1", "--steps")
    assert out.returncode == 0, out.stdout + out.stderr
    for expected in (
        "By hand 1 of 3",
        "4 move(s); drawn: root, order",
        "pick 1",
        "root: 8 (3 (1, -), 10)",
        "swap h[0] , h[1]",
        "link 1 , None",
        "cut off: 2 -> 3 -> None",
        "(nothing is left to do)",
    ):
        assert expected in out.stdout, f"--steps should print {expected!r}:\n{out.stdout}"
    out = run("test", "lshape01")
    assert out.returncode == 0 and "✓ 1. " in out.stdout and "✓ 3. " in out.stdout, out.stdout + out.stderr
    out = run("learn", "sh2")
    assert out.returncode == 0 and "✓ 2. total is the number of values added" in out.stdout, out.stdout + out.stderr


def test_selfcheck_validates_hand_blocks_and_labs(shapes):
    def selfcheck():
        return subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=shapes["root"], env=shapes["env"], capture_output=True, text=True)

    def findings(out):
        return sorted(line.strip() for line in out.stdout.splitlines() if line.strip().startswith(("warn", "FAIL")))

    base = selfcheck()
    # The made-up lessons have one question each, which selfcheck reports; nothing else is wrong with them.
    assert "2 lessons" in base.stdout, base.stdout + base.stderr
    assert not [x for x in findings(base) if x.startswith("FAIL") and "needs at least two questions" not in x], base.stdout
    root = shapes["root"]
    head = '+++\nid = "{id}"\ntitle = "Broken"\nminutes = 5\n{extra}requires = []\nsummary = "s"\n+++\n\nSome teaching.\n\n'
    hand_block = "::: hand {options}\n{prompt}\n\n```python\n{code}\n```\n:::\n\n"
    heap = "h = [3, 1, 2]\n"
    chain = NODE_CLASS + "\nhead = ListNode(1, ListNode(2, ListNode(3)))\n"
    broken = root / "learn" / "01_shapes" / "03_broken.md"
    broken.write_text(
        head.format(id="sh3", extra="")
        + hand_block.format(options="show=h", prompt="Mixed.", code=heap + "h[0], h[1] = h[1], h[0]  #! swap h[0], h[1]\nx = h[0]  #! pick h[0]")
        + hand_block.format(options="", prompt="Nothing drawn.", code=heap + "x = h[0]  #! pick h[0]")
        + hand_block.format(options="show=h", prompt="A question.", code=heap + "x = h[0]  #! pick h[0]\ny = 1  #? y")
        + hand_block.format(options="show=h", prompt="", code=heap + "x = h[0]  #! pick h[0]")
        + hand_block.format(options="show=h", prompt="No move.", code=heap + "x = h[0]")
        + hand_block.format(options="show=h", prompt="Never runs.", code=heap + "if h[0] > 5:\n    x = h[0]  #! pick h[0]")
        + hand_block.format(options="show=h", prompt="Not shown.", code=heap + "g = [1]\nx = g[0]  #! pick g[0]")
        + hand_block.format(options="show=h", prompt="Out of range.", code=heap + "x = 1  #! pick h[7]")
        + hand_block.format(options="show=head", prompt="Cut off.", code=chain + "second = head.next\nhead.next = None  #! link head -> None\nsecond.next = head  #! link second -> head")
        + hand_block.format(options="show=head", prompt="Same value twice.", code=chain + "head.next.next.val = 1\nx = 1  #! pick head")
        + hand_block.format(options="show=h", prompt="Too long.", code="h = list(range(20))\nfor i in range(13):\n    x = h[i]  #! pick h[i]")
        + hand_block.format(options="show=h", prompt="Bad swap.", code=heap + "x = 1  #! swap h[0], h[0]")
        + hand_block.format(options="show=head", prompt="Bad link.", code=chain + "x = 1  #! link None -> head")
        + "::: trace calls=nope\n```python\nx = 1\ny = x + 1  #! pick x\nprint(y)\n```\n:::\n\n"
        + "::: trace calls=nope\n```python\nx = 1\ny = x + 1\nprint(y)\n```\n:::\n\n"
        + "::: exercise lshape01 build\n:::\n\n"
        + choice_block("quiz", "The question of sh3")
    )
    lab = root / "learn" / "01_shapes" / "04_empty_lab.md"
    lab.write_text(head.format(id="sh4", extra='kind = "lab"\n') + choice_block("quiz", "The question of sh4") + choice_block("quiz", "Another question of sh4"))
    solution = root / "solutions" / "learn" / "01_shapes" / "lshape01_counter.py"
    tests = root / "tests" / "learn" / "01_shapes" / "test_lshape01_counter.py"
    kept = (solution.read_text(), tests.read_text())
    try:
        text = selfcheck().stdout
        for expected in (
            "mixes pick and swap moves; a by-hand exercise has one kind of move",
            "say what is drawn: '::: hand show=<variable>[,<variable>]'",
            "a by-hand exercise asks for moves ('#! pick ...'), not for values ('#?')",
            "the task is missing (the learner never sees the program)",
            "needs at least one line that ends in a move",
            "no line with a '#!' move ever runs",
            "the cell is in `g`, which is not a variable named in show=",
            "h[7] is not a cell: the index is 7 and the length 3",
            "the node cannot be reached from the variables in show= (or keep=), so it is not drawn",
            "two nodes show the same value (1)",
            "asks for 13 moves; keep a by-hand exercise within 12",
            "swap needs two different cells or two different nodes",
            "link needs a node and then a node or None",
            "'#!' moves belong in a '::: hand' block",
            "calls=nope: the program never calls a function `nope`",
            "a 'build' exercise belongs in a lab (kind = \"lab\" in the header)",
            "a lab has exactly one '::: exercise <id> build' block (it has 0)",
        ):
            assert expected in text, f"selfcheck should report {expected!r}:\n{text}"
        broken.write_text(LAB_LESSON.replace('id = "sh2"', 'id = "sh3"').replace("lshape01 build", "lshape01 build\n:::\n\n::: exercise lshape01 build"))
        lab.unlink()
        tests.write_text(kept[1].replace("def test_step2_total", "def test_total").replace("def test_step3_remove", "def test_step7_remove"))
        text = selfcheck().stdout
        for expected in (
            "test `test_total` of lshape01 must be named test_step<N>_..., with N from 1 to 3",
            "test `test_step7_remove` of lshape01 must be named test_step<N>_..., with N from 1 to 3",
            "step 2 of lshape01 ('`total` is the number of values added') has no test named test_step2_...",
            "a lab has exactly one '::: exercise <id> build' block (it has 2)",
        ):
            assert expected in text, f"selfcheck should report {expected!r}:\n{text}"
        tests.write_text(kept[1])
        solution.write_text(kept[0].replace('    "`remove` takes one away again",\n', ""))
        assert 'lshape01 needs STEPS = ["...", ...] with at least three steps (it has 2)' in selfcheck().stdout
    finally:
        broken.unlink(missing_ok=True)
        lab.unlink(missing_ok=True)
        solution.write_text(kept[0])
        tests.write_text(kept[1])
    assert findings(selfcheck()) == findings(base)


# ----------------------------------------------------------------------------- phase 4: grids, tables, graphs, planner

HAND_GRID = """::: hand show=grid,seen grid=grid shade=grid[seen]
Click the open cells in reading order.

```python
grid = ["..#", ".#."]
seen = []
for r in range(2):
    for c in range(3):
        if grid[r][c] == ".":
            seen.append((r, c))  #! pick grid[r][c]
```

Row by row.
:::

"""

HAND_GRAPH = """::: hand show=adj,order graph=adj
Click A, then its neighbours in the order they are listed.

```python
adj = {"A": ["B", "C"], "B": ["A"], "C": ["A"]}
order = []
for node in ["A"] + adj["A"]:
    order.append(node)  #! pick adj[node]
```

Level by level.
:::

"""

TRACE_TABLE = """::: trace table=ways labels=ways[names] graph=adj values=adj[ways] intervals=spans
Watch the table fill.

```python
names = "abcd"
adj = [[1], [2], [3], []]
spans = [[1, 3], [2, 6]]
ways = [1, 1, 0, 0]
for i in range(2, 4):
    ways[i] = ways[i - 1] + ways[i - 2]
print(ways[-1])
```

Each cell is the sum of the two before it.
:::

"""

DEEP_LESSON = '+++\nid = "dr2"\ntitle = "Lesson dr2"\nminutes = 20\ntier = "deep"\nrequires = []\nsummary = "Goes deeper."\n+++\n\nMore.\n\n' + choice_block("quiz", "The question of dr2")

DRAW_FILES = {
    "learn/01_draw/README.md": path_module("Drawings"),
    "learn/01_draw/01_grids.md": path_lesson("dr1", HAND_GRID + HAND_GRAPH + TRACE_TABLE),
    "learn/01_draw/02_deeper.md": DEEP_LESSON,
}


@pytest.fixture(scope="module")
def drawings(tmp_path_factory):
    info, proc = start_gym(tmp_path_factory.mktemp("learn-drawings"), DRAW_FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def test_drawing_options_parse(tmp_path):
    lesson = ls.parse_lesson(write_lesson(tmp_path, DRAW_FILES["learn/01_draw/01_grids.md"]))
    grid, graph, trace = (b["options"] for b in lesson.blocks if b["kind"] in ("hand", "trace"))
    assert (grid["grid"], grid["shade"], grid["show"]) == (["grid"], {"grid": ["seen"]}, ["grid", "seen"])
    assert (graph["graph"], graph["grid"]) == (["adj"], [])
    assert (trace["table"], trace["labels"], trace["values"], trace["intervals"]) == (["ways"], {"ways": ["names"]}, {"adj": ["ways"]}, ["spans"])
    text = "::: trace grid=g cell=g[r][c] cell=g[nr][nc] forest=parent\n```python\nx = 1\n```\n:::\n"
    opts = ls.parse_body(text.splitlines(), "x")[0]["options"]
    assert (opts["cells"], opts["forest"]) == ({"g": [["r", "c"], ["nr", "nc"]]}, ["parent"])
    text = "::: trace table=dp labels=dp[s,s] shade=dp[seen,seen]\n```python\nx = 1\n```\n:::\n"
    opts = ls.parse_body(text.splitlines(), "x")[0]["options"]
    assert (opts["labels"], opts["shade"]) == ({"dp": ["s", "s"]}, {"dp": ["seen"]}), "labels= is read by position"
    for bad in ("cell=g[r]", "grid=g[r]", "shade=seen", "labels=dp"):
        with pytest.raises(ls.LessonError, match="cannot read the option"):
            ls.parse_body(f"::: trace {bad}\n```python\nx = 1\n```\n:::\n".splitlines(), "x")


def test_a_trace_sends_tables_graphs_and_intervals(drawings):
    view = ok(drawings, "POST", "/api/learn/lesson/dr1/open", {"mode": "lesson"})
    t = ok(drawings, "POST", "/api/learn/trace", {"lesson": "dr1", "key": block_of(view, "trace")["key"]})
    assert (t["table"], t["grid"], t["labels"], t["intervals"], t["values"]) == (["ways"], ["ways"], {"ways": ["names"]}, ["spans"], {"adj": ["ways"]})
    assert t["graph"]["adj"]["flow"] == "right" and [n for n, _, _ in t["graph"]["adj"]["nodes"]] == [0, 1, 2, 3]
    io = [s["io"] for s in t["steps"] if "io" in s]
    assert io[0] == {"reads": [["ways", 1], ["ways", 0]], "writes": [["ways", 2]]} and io[-1] == {"reads": [["ways", 3]], "writes": []}


def test_by_hand_on_a_grid_and_on_a_graph(drawings):
    view = ok(drawings, "POST", "/api/learn/lesson/dr1/open", {"mode": "lesson"})
    grid, graph = (b for b in view["blocks"] if b["kind"] == "hand")

    def move(block, n, **payload):
        return call(drawings, "POST", "/api/learn/hand/move", {"lesson": "dr1", "key": block["key"], "n": n, **payload})[1]

    first = ok(drawings, "POST", "/api/learn/hand", {"lesson": "dr1", "key": grid["key"]})["view"]
    assert (first["grid"], first["shade"], first["extra"]) == (["grid"], {"grid": ["seen"]}, {})
    assert first["text"] == ["grid (row: cells from column 0):\n  0: . . #\n  1: . # .", "seen = []"]
    for bad in ([{"cell": ["grid", 0]}], [{"cell": ["grid", 0, 1]}], [{"cell": ["grid", "0", "0"]}], [{"cell": ["seen", 0, 0]}]):
        assert move(grid, 0, targets=bad)["correct"] is False, bad
    for n, (r, c) in enumerate([(0, 0), (0, 1), (1, 0), (1, 2)]):
        got = move(grid, n, targets=[{"cell": ["grid", r, c]}])
        assert got["correct"] is True and got["move"] == [{"cell": ["grid", r, c]}], got
    assert learning.hand_names(got["view"], got["move"]) == ["grid[1][2]"]
    assert learning.hand_targets(first, "pick", "0, 1") == learning.hand_targets(first, "pick", "grid[0][1]") == [{"cell": ["grid", 0, 1]}]
    assert move(grid, 4, done=True)["correct"] is False, "four wrong tries came first"

    first = ok(drawings, "POST", "/api/learn/hand", {"lesson": "dr1", "key": graph["key"]})["view"]
    assert first["graph"]["adj"] == {"nodes": [["A", 0.5, 0], ["B", 0.0, 1], ["C", 1.0, 1]], "directed": False, "flow": "down"}
    assert move(graph, 0, targets=[{"cell": ["adj", "B"]}])["correct"] is False and move(graph, 0, targets=[{"cell": ["adj", 0]}])["correct"] is False
    for n, node in enumerate("ABC"):
        got = move(graph, n, targets=[{"cell": ["adj", node]}])
        assert got["correct"] is True, got
    assert learning.hand_names(first, got["move"]) == ["C"], "a node of a graph is named by its key"
    assert learning.hand_targets(first, "pick", "B") == [{"cell": ["adj", "B"]}]
    assert move(graph, 3, done=True)["finished"] is True


def test_selfcheck_validates_drawings(drawings):
    def selfcheck():
        out = subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=drawings["root"], env=drawings["env"], capture_output=True, text=True)
        return out.stdout + out.stderr

    assert "dr1" not in "".join(line for line in selfcheck().splitlines() if "block" in line), "the drawings of dr1 are all valid"
    head = '+++\nid = "dr3"\ntitle = "Broken"\nminutes = 5\nrequires = ["dr2"]\nsummary = "s"\n+++\n\nSome teaching.\n\n'
    trace = "::: trace {options}\n```python\n{code}\nprint(1)\n```\n:::\n\n"
    hand_block = "::: hand {options}\nDo it.\n\n```python\n{code}\n```\n:::\n\n"
    rows = "g = [[1, 2], [3, 4]]\nh = [1, 2]\nr = c = 0\n"
    broken = drawings["root"] / "learn" / "01_draw" / "03_broken.md"
    broken.write_text(
        head
        + trace.format(options="grid=h", code=rows + "x = g[r][c]")
        + trace.format(options="cell=g[r][c]", code=rows + "x = g[r][c]")
        + trace.format(options="shade=h[seen]", code=rows + "seen = set()")
        + trace.format(options="graph=adj", code='adj = {"A": ["B"]}\nx = 1')
        + trace.format(options="graph=adj", code="adj = [[] for _ in range(11)]\nx = 1")
        + trace.format(options="forest=p intervals=xs", code='p = ["a"]\nxs = [[3, 1]]\nx = 1')
        + trace.format(options="table=dp labels=dp[a,b,c]", code='a = b = c = "x"\ndp = [[0] * 11]\nx = 1')
        + hand_block.format(options="show=g", code=rows + "x = 1  #! pick g[r][c]")
        + hand_block.format(options="show=g", code=rows + "x = 1  #! pick g[r]")
        + hand_block.format(options="show=d", code='d = {"A": 1}\nx = 1  #! pick d["A"]')
        + choice_block("quiz", "The question of dr3")
    )
    try:
        text = selfcheck()
        for expected in (
            "`h` cannot be drawn as a grid (grid=h)",
            "cell=g[...] needs `g` to be drawn with grid= or table=",
            "shade=h[...] needs `h` to be drawn with grid=, table= or graph=",
            "has a neighbour that is not a key of the dict",
            "has 11 nodes; keep a drawn graph within 10",
            "`p` cannot be drawn as a forest (forest=p)",
            "`xs` cannot be drawn as intervals (intervals=xs)",
            "labels=dp[...] takes one name (a list) or two (rows, then columns)",
            "`dp` is too large to draw as a grid: keep it within 8 rows and 10 columns",
            "a cell `g[row][column]` can be clicked only in a grid; add grid=g",
            "`g` is a list of lists, and its rows cannot be clicked",
            "`d` is a dict; its entries can be clicked only as the nodes of a graph (graph=d)",
            "is a core lesson but requires 'dr2', which is tier \"deep\"",
        ):
            assert expected in text, f"selfcheck did not report: {expected}\n{text}"
    finally:
        broken.unlink()


def test_the_planner_fits_lessons_to_weeks_and_hours(drawings):
    v = ok(drawings, "GET", "/api/learn/plan")
    assert v["set"] is False and v["lessons"] == {"core": 1, "deep": 1} and v["minutes"] == {"core": 5, "deep": 20}
    assert [p["hours"] for p in v["paces"]] == [3, 5, 8, 12] and all(p["core"] == 1 for p in v["paces"])
    for bad in ({"hours": 0, "weeks": 4}, {"hours": 5, "weeks": 0}, {"hours": "5", "weeks": 4}, {"hours": 5, "weeks": 2.5}, {"hours": 5}):
        assert call(drawings, "POST", "/api/learn/plan", bad)[0] == 400, bad
    v = ok(drawings, "POST", "/api/learn/plan", {"hours": 0.5, "weeks": 2})
    assert (v["set"], v["fits"], v["week"], v["weeks_left"], v["per_week"], v["deep"]) == (True, True, 1, 2, 27, False)
    assert [[x["id"] for x in w["lessons"]] for w in v["schedule"]] == [["dr1"]] and v["schedule"][0]["now"] is True
    assert [x["id"] for x in v["left_out"]] == ["dr2"], "a lesson that goes deeper is planned only when asked for"
    v = ok(drawings, "POST", "/api/learn/plan", {"hours": 0.5, "weeks": 1, "deep": True})
    assert [[x["id"] for x in w["lessons"]] for w in v["schedule"]] == [["dr1", "dr2"]] and v["left_out"] == [] and v["fits"] is True
    v = ok(drawings, "POST", "/api/learn/plan", {"hours": 0.5, "weeks": 1, "deep": False})
    course = ok(drawings, "GET", "/api/learn")
    assert course["planner"]["set"] and [x["id"] for x in course["planner"]["this_week"]] == ["dr1"]
    assert ok(drawings, "GET", "/api/today")["learn"]["planner"]["week"] == 1

    def run(*args):
        return subprocess.run([sys.executable, "gym.py", *args], cwd=drawings["root"], env={**drawings["env"], "NO_COLOR": "1"}, capture_output=True, text=True, stdin=subprocess.DEVNULL)

    out = run("learn", "--plan")
    assert out.returncode == 0 and "Your plan: 0.5 h a week for 1 weeks, the core lessons" in out.stdout and "On track" in out.stdout, out.stdout + out.stderr
    assert "← this week" in out.stdout and "Left out, they go deeper: dr2" in out.stdout
    assert run("learn", "--plan", "--hours", "3").returncode != 0, "hours without weeks is not a plan"

    # nine days later the single week of the plan is over, and what is left is late
    edit_state(drawings, lambda s: s["learn"]["planner"].update(start=days_ago(9)))
    v = ok(drawings, "GET", "/api/learn/plan")
    assert (v["over"], v["fits"], v["weeks_left"], v["needed_hours"], v["weeks_needed"]) == (True, False, 0, 0.5, 1)
    assert v["schedule"][0]["late"] is True and v["schedule"][0]["n"] == 2
    assert "The weeks of the plan are over" in run("learn", "--plan").stdout
    assert "needs 0.5 h a week" in run("learn").stdout

    out = run("learn", "--plan", "--hours", "2", "--weeks", "3", "--deep")
    assert out.returncode == 0 and "2 h a week for 3 weeks, all lessons" in out.stdout and "dr2" in out.stdout, out.stdout + out.stderr
    assert "Plan removed" in run("learn", "--plan", "off").stdout
    assert ok(drawings, "GET", "/api/learn/plan")["set"] is False
    assert "No plan yet." in run("learn", "--plan").stdout
    assert ok(drawings, "POST", "/api/learn/plan", {"clear": True})["set"] is False


# ----------------------------------------------------------------------------- phase 5: arrays, and the parts of the course


def part_module(title: str, part: str) -> str:
    return f'+++\ntitle = "{title}"\nsummary = "A module for the tooling tests."\npart = "{part}"\n+++\n\nAn introduction.\n'


TRACE_ARRAYS = """::: trace table=x shade=x[mask] labels=x[names] hide=tmp
Watch the cells.

```python
import numpy as np

names = ["a", "b"]
x = np.arange(6).reshape(2, 3)
mask = x > 3
x[mask] = 0
tmp = np.zeros((20, 20))
best = x.max(axis=1)  #? best
```

Two cells were set to zero.
:::

"""

HAND_ARRAY = """::: hand show=x
Click the cells of row 1 from left to right.

```python
import numpy as np

x = np.arange(6).reshape(2, 3)
for c in range(3):
    v = x[1, c]  #! pick x[1, c]
```

A row lies side by side.
:::

"""

PART_FILES = {
    "learn/01_first/README.md": path_module("First"),
    "learn/01_first/01_one.md": path_lesson("ma1"),
    "learn/01_first/02_two.md": path_lesson("ma2"),
    "learn/01_first/placement.md": choice_block("quiz", "First one") + "\n" + choice_block("quiz", "First two"),
    "learn/02_second/README.md": part_module("Second", "tensors"),
    "learn/02_second/01_one.md": path_lesson("mb1", TRACE_ARRAYS + HAND_ARRAY),
    "learn/02_second/02_two.md": path_lesson("mb2"),
    "learn/02_second/placement.md": choice_block("quiz", "Second one"),
}


@pytest.fixture(scope="module")
def two_parts(tmp_path_factory):
    info, proc = start_gym(tmp_path_factory.mktemp("learn-parts"), PART_FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def answer_quiz(gym, lesson_id):
    view = ok(gym, "POST", f"/api/learn/lesson/{lesson_id}/open", {})
    key = next(b["key"] for b in view["blocks"] if b["kind"] == "quiz")
    return ok(gym, "POST", f"/api/learn/lesson/{lesson_id}/answer", {"key": key, "choice": 0})


def test_each_part_of_the_course_has_its_own_next_lesson(two_parts):
    course = ok(two_parts, "GET", "/api/learn")
    assert [(p["id"], p["done"], p["total"], p["next"]["id"]) for p in course["parts"]] == [("algorithms", 0, 2, "ma1"), ("tensors", 0, 2, "mb1")]
    assert course["next"]["id"] == "ma1" and [m["part"] for m in course["modules"]] == ["algorithms", "tensors"]
    assert course["parts"][1]["placement"] == {"questions": 1, "taken": None, "applied": None}
    ok(two_parts, "POST", "/api/learn/lesson/mb1/open", {})
    course = ok(two_parts, "GET", "/api/learn")
    assert course["next"]["id"] == "mb1", "the next lesson comes from the part the learner worked on last"
    assert answer_quiz(two_parts, "mb2")["just_done"], "either part can be worked on in any order"
    assert [p["done"] for p in ok(two_parts, "GET", "/api/learn")["parts"]] == [0, 1]


def test_the_placement_check_covers_one_part(two_parts):
    ok(two_parts, "POST", "/api/learn/level", {"level": "refresh"})
    assert [m["id"] for m in ok(two_parts, "GET", "/api/learn/placement")["modules"]] == ["01_first"], "the first part unless named"
    assert call(two_parts, "GET", "/api/learn/placement/cooking")[0] == 400
    run = ok(two_parts, "POST", "/api/learn/placement/start", {"part": "tensors"})
    assert run["part"] == "tensors" and [x["module"]["id"] for x in run["items"]] == ["02_second"]
    place(two_parts, run["items"][0], choice=0)
    result = ok(two_parts, "POST", "/api/learn/placement/finish", {})
    assert result["part"] == {"id": "tensors", "title": ls.PARTS["tensors"], "sets_level": False}
    assert [(m["id"], m["proposed"]) for m in result["modules"]] == [("02_second", "skip")]
    assert result["level"] == "refresh", "this part says nothing about the level: it stays as it is"
    course = ok(two_parts, "GET", "/api/learn")
    assert [bool(p["placement"]["taken"]) for p in course["parts"]] == [False, True]

    run = ok(two_parts, "POST", "/api/learn/placement/start", {})
    place(two_parts, run["items"][0], choice=0)
    place(two_parts, run["items"][1], choice=1)
    first = ok(two_parts, "POST", "/api/learn/placement/finish", {})
    assert [(m["id"], m["proposed"]) for m in first["modules"]] == [("01_first", "check")]
    ok(two_parts, "POST", "/api/learn/placement/apply", {"plan": {"01_first": "check"}, "level": "standard"})
    course = ok(two_parts, "POST", "/api/learn/placement/apply", {"part": "tensors", "plan": {"02_second": "check"}, "level": "standard"})
    assert [m["plan"] for m in course["modules"]] == ["check", "check"], "a plan for one part leaves the other part's plan alone"
    course = ok(two_parts, "POST", "/api/learn/placement/apply", {"part": "tensors", "plan": {}, "level": "standard"})
    assert [m["plan"] for m in course["modules"]] == ["check", None]


def test_a_plan_can_cover_one_part(two_parts):
    v = ok(two_parts, "GET", "/api/learn/plan")
    assert [(p["id"], p["chosen"]) for p in v["parts"]] == [("algorithms", True), ("tensors", True)]
    assert call(two_parts, "POST", "/api/learn/plan", {"hours": 1, "weeks": 1, "parts": []})[0] == 400
    assert call(two_parts, "POST", "/api/learn/plan", {"hours": 1, "weeks": 1, "parts": ["cooking"]})[0] == 400
    v = ok(two_parts, "POST", "/api/learn/plan", {"hours": 1, "weeks": 1, "parts": ["tensors"]})
    assert [x["id"] for w in v["schedule"] for x in w["lessons"]] == ["mb1"] and v["lessons"]["core"] == 1
    assert [(p["id"], p["chosen"], p["lessons"]) for p in v["parts"]] == [("algorithms", False, 2), ("tensors", True, 1)]
    v = ok(two_parts, "POST", "/api/learn/plan", {"hours": 1, "weeks": 1})
    assert [x["id"] for w in v["schedule"] for x in w["lessons"]] == ["ma1", "ma2", "mb1"], "without a choice: the whole course"

    def run(*args):
        return subprocess.run([sys.executable, "gym.py", *args], cwd=two_parts["root"], env={**two_parts["env"], "NO_COLOR": "1"}, capture_output=True, text=True, stdin=subprocess.DEVNULL)

    out = run("learn", "--plan", "--hours", "1", "--weeks", "1", "--part", "algorithms")
    assert out.returncode == 0 and f"the core lessons of {ls.PARTS['algorithms']}" in out.stdout and "mb1" not in out.stdout, out.stdout + out.stderr
    out = run("learn")
    assert ls.PARTS["tensors"].upper() in out.stdout and f"Next in {ls.PARTS['algorithms']}: ma1" in out.stdout, out.stdout
    assert "asks 1 short questions" in run("learn", "--placement", "--part", "tensors").stdout
    assert ok(two_parts, "POST", "/api/learn/plan", {"clear": True})["set"] is False


def test_arrays_in_a_trace_and_in_a_by_hand_exercise(two_parts):
    view = ok(two_parts, "POST", "/api/learn/lesson/mb1/open", {})
    keys = {b["kind"]: b["key"] for b in view["blocks"]}
    t = ok(two_parts, "POST", "/api/learn/trace", {"lesson": "mb1", "key": keys["trace"]})
    assert "x" in t["grid"] and t["table"] == ["x"] and t["shade"] == {"x": ["mask"]} and t["labels"] == {"x": ["names"]}
    writes = next(s["io"]["writes"] for s in t["steps"] if s.get("io") and s["io"]["writes"])
    assert writes == [["x", 1, 1], ["x", 1, 2]], "the cells the mask picks are known before the line runs"
    at = next(i for i, s in enumerate(t["steps"]) if "ask" in s)
    for given, right in (("[2, 3]", True), ("[2,5]", False)):
        assert ok(two_parts, "POST", "/api/learn/trace/check", {"lesson": "mb1", "key": keys["trace"], "step": at, "answer": given})["correct"] is right
    v = ok(two_parts, "POST", "/api/learn/hand", {"lesson": "mb1", "key": keys["hand"]})["view"]
    assert v["text"] == ["x (row: cells from column 0):\n  0: 0 1 2\n  1: 3 4 5"] and v["grid"] == ["x"]
    move = {"lesson": "mb1", "key": keys["hand"], "n": 0}
    assert ok(two_parts, "POST", "/api/learn/hand/move", {**move, "targets": [{"cell": ["x", 0, 0]}]})["correct"] is False
    assert ok(two_parts, "POST", "/api/learn/hand/move", {**move, "targets": [{"cell": ["x", 1, 0]}]})["correct"] is True


def test_moves_on_arrays_can_be_typed():
    from gymlib import learning

    grid = {"t": "array", "shape": [2, 3], "n": 2, "items": [{"t": "row", "n": 3, "items": [{"t": "int", "r": "0"}] * 3}] * 2}
    row = {"t": "array", "shape": [3], "n": 3, "items": [{"t": "int", "r": "0"}] * 3}
    view = {"vars": [["x", grid], ["y", row]], "objs": {}, "grid": ["x"]}
    assert learning.hand_targets(view, "pick", "x[1, 2]") == learning.hand_targets(view, "pick", "x[1][2]") == [{"cell": ["x", 1, 2]}]
    assert learning.hand_targets(view, "pick", "y[2]") == [{"cell": ["y", 2]}]
    assert learning.hand_targets(view, "swap", "x[0, 1], x[1, 2]") == [{"cell": ["x", 0, 1]}, {"cell": ["x", 1, 2]}]


def test_selfcheck_reports_arrays_that_cannot_be_drawn(two_parts):
    broken = two_parts["root"] / "learn" / "02_second" / "03_broken.md"
    trace = "::: trace {options}\nWatch.\n\n```python\nimport numpy as np\n\n{code}\ny = 1\nz = 2\n```\n\nDone.\n:::\n\n"
    hand = "::: hand show=x\nClick.\n\n```python\nimport numpy as np\n\n{code}\n```\n\nDone.\n:::\n\n"
    broken.write_text(
        path_lesson("mb3")
        + "\n"
        + trace.format(options="", code="wide = np.zeros((2, 9))")
        + trace.format(options="", code="long = np.zeros(15)")
        + trace.format(options="table=huge", code="huge = np.zeros((20, 20))")
        + trace.format(options="graph=g", code="g = np.zeros((2, 2))")
        + trace.format(options="hide=tmp", code="tmp = np.zeros((2, 9))")
        + hand.format(code="x = np.zeros((2, 3))\nv = 1  #! pick x[1]")
    )
    (two_parts["root"] / "learn" / "02_second" / "README.md").write_text(part_module("Second", "cooking"))
    try:
        out = subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=two_parts["root"], env={**two_parts["env"], "NO_COLOR": "1"}, capture_output=True, text=True)
        assert out.returncode == 1
        for expected in (
            "`wide` has shape (2, 9), too large to draw",
            "`long` has shape (15,), too large to draw",
            "`huge` has shape (20, 20): only arrays of at most 160 cells",
            "`g` is an array; graph= draws Python lists and dicts",
            "`x` has shape (2, 3): name one cell of it",
            "part = 'cooking' is not one of: algorithms, tensors",
        ):
            assert expected in out.stdout, f"selfcheck did not report: {expected}\n{out.stdout}"
        assert "tmp" not in out.stdout, "a hidden array may have any size"
    finally:
        broken.unlink()
        (two_parts["root"] / "learn" / "02_second" / "README.md").write_text(PART_FILES["learn/02_second/README.md"])
