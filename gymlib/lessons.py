"""Lessons for the Learn mode: learn/<module>/<nn>_<slug>.md (format and rules: learn/AUTHORING.md).

A lesson is Markdown with a TOML header between '+++' lines and a few interactive blocks::

    +++
    id = "hash1"
    title = "Remember what you have seen"
    minutes = 30
    tier = "core"                    # core | deep
    requires = ["pyds3"]             # lesson ids
    leads_to = ["alg02", "alg01"]    # gym exercises this lesson prepares
    summary = "One line for the course map."
    +++

    Markdown prose...

    ```python run                    <- a snippet the learner can edit and run
    print(sorted({3, 1, 2}))
    ```

    ::: predict                      <- the answer is whatever the code prints
    What does this print?
    ```python
    ...
    ```
    Explanation shown after answering.
    :::

    ::: quiz
    Question?
    - [ ] a wrong option :: feedback that names the wrong belief
    - [x] the right option :: why it is right
    ---
    Optional explanation shown once it is answered.
    :::

    ::: arrange                      <- the learner puts the shuffled lines in order
    ```python
    ...a correct program that prints something...
    ```
    :::

    ::: explain                      <- answered in the learner's own words, then self-graded
    In one sentence: why ...?
    ---
    Model answer.
    :::

    ::: trace span=nums[lo..hi]      <- the program is stepped through with its variables drawn (see tracer.py)
    Watch what `lo` and `hi` do.
    ```python
    ...a short program; a line ending in '#? lo' asks for `lo` before it shows that line running...
    ```
    What to notice, shown at the end.
    :::

    ::: hand show=root               <- a by-hand exercise: the learner makes the program's moves by clicking
    Click the nodes in the order an in-order walk visits them.
    ```python
    ...a program, never shown; a line ending in '#! pick node' is a move the learner has to make...
    ```
    What to notice, shown at the end.
    :::

    ::: exercise lhash01 complete    <- an exercise from solutions/learn/<module>/ (complete | write | build)
    Optional introduction.
    :::

    ::: note Coming from Java or C++
    ...
    :::

A module is a folder learn/<nn>_<name>/ with a README.md: a '+++' header (title, summary, optional_for) and an
introduction in Markdown. `lang = "cpp"` or "rust" in that header shows the module only to learners who use that
language, and `optional_in = ["cpp", "rust"]` marks one that they may pass over.

The code of `run`, `predict` and `arrange` blocks may be a whole program in C++ or Rust (```cpp, ```rust). A lesson
written with Python programs can have a companion per language, <nn>_<slug>.cpp.md and <nn>_<slug>.rust.md: Markdown,
runnable programs and notes, shown before the lesson's first exercise to learners who use that language.

Two more optional files hold questions that belong to the module, not to one lesson:

    placement.md    '::: quiz' and '::: predict' blocks for the placement check (two or three per module)
    patterns.md     '::: pattern <lesson id>' blocks: a problem in a few lines and the techniques to choose from,
                    written like a quiz. They are mixed across modules in the "which pattern?" practice.
"""

from __future__ import annotations

import ast
import hashlib
import math
import random
import re
import textwrap
import tomllib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

from gymlib import langs, tracer
from gymlib.catalog import load_catalog
from gymlib.loader import ROOT
from gymlib.runner import run_snippet

LEARN = ROOT / "learn"
MODULE_RE = re.compile(r"^\d{2}[a-z]?_[a-z0-9_]+$")  # 00c_... sorts between 00_... and 01_...
LESSON_FILE_RE = re.compile(r"^\d{2}_[a-z0-9_]+\.md$")
COMPANION_RE = re.compile(r"^(?P<stem>\d{2}_[a-z0-9_]+)\.(?P<lang>cpp|rust)\.md$")  # the same lesson in another language
COMPANION_KINDS = ("md", "run", "note")
LIKE_RE = re.compile(r"(?P<kind>trace|predict|run)(?P<n>[1-9])")  # like=trace1 on a companion's program
ID_RE = re.compile(r"^[a-z]+\d{1,2}$")
LEVELS = ("new", "standard", "refresh")  # the learner's level (learning.py), used by a module's optional_for
TIERS = ("core", "deep")
# The parts of the course (`part` in a module's README; the first is the default). Each has its own next lesson and
# placement check, and a plan may cover one of them: nobody has to finish graphs before they learn NumPy.
PARTS = {"algorithms": "Data structures and algorithms", "tensors": "NumPy, PyTorch and model architectures"}
QUESTION_KINDS = ("predict", "quiz", "explain")  # asked again in reviews
GRADED_KINDS = QUESTION_KINDS + ("hand",)  # must be resolved before a lesson is done
ROLES = ("complete", "write", "build")
REQUIRED_ROLES = ("write", "build")  # exercises that must pass before a lesson is done
LESSON_KINDS = ("lesson", "lab")  # a lab builds one structure step by step: its exercise has the role 'build'
CONTAINERS = ("predict", "quiz", "arrange", "explain", "trace", "hand", "exercise", "note")
MODULE_FILES = ("README.md", "placement.md", "patterns.md")

FENCE_RE = re.compile(r"^(?P<indent>[ \t]*)(?P<fence>`{3,}|~{3,})[ \t]*(?P<info>[^`\n]*)$")
OPEN_RE = re.compile(r"^:::[ \t]*(?P<kind>[a-z]+)\b[ \t]*(?P<args>.*?)[ \t]*$")
CLOSE_RE = re.compile(r"^:::[ \t]*$")
OPTION_RE = re.compile(r"^- \[(?P<mark> |x|X)\] (?P<text>.+)$")

VALIDATION_TIMEOUT_S = 10.0
MAX_PREDICT_LINES = 8  # an answer the learner has to type must stay short
MAX_ARRANGE_WIDTH = 84
MAX_TRACE_STEPS = 90  # more than this is too long to step through attentively
MAX_TRACE_ASKS = 8
MAX_TRACE_WIDTH = 64  # the code shares the row with the drawing of its variables
MAX_PLACEMENT = 3  # questions per module in the placement check
MAX_HAND_MOVES = 12  # moves in one by-hand exercise
MAX_CALLS = 40  # calls in the drawing of a recursion (calls=)
MAX_GRID_ROWS, MAX_GRID_COLS = 8, 10  # a grid or a table of rows next to the code
MAX_ARRAY_ROWS, MAX_ARRAY_COLS, MAX_ARRAY_CELLS = 16, 8, 14  # an array: rows of all its grids, columns, one axis
MAX_GRAPH_NODES = 10  # nodes of one drawn graph
MAX_INTERVALS = 8  # bars in one drawing of intervals

# Options of a trace block: '::: trace span=nums[lo..hi] mark=nums[i,j] stack=st queue=q hide=tmp,n heap=h calls=fib',
# and for grids, tables and graphs 'grid=g cell=g[r][c] shade=g[seen] table=dp labels=dp[a,b] graph=adj
# values=adj[dist] forest=parent intervals=xs'.
# A hand block takes the same ones (but hide) and show=a,b: the variables that are drawn.
SPAN_RE = re.compile(r"^(?P<seq>[A-Za-z_]\w*)\[(?P<a>[A-Za-z_]\w*)(?P<sep>\.\.|:)(?P<b>[A-Za-z_]\w*)\]$")
STEP_TEST_RE = re.compile(r"^test_step(?P<n>\d+)_")  # the tests of a lab's 'build' exercise name their step
MARK_RE = re.compile(r"^(?P<seq>[A-Za-z_]\w*)\[(?P<names>[A-Za-z_]\w*(?:,[A-Za-z_]\w*)*)\]$")
NAMES_RE = re.compile(r"^[A-Za-z_]\w*(?:,[A-Za-z_]\w*)*$")
CELL_RE = re.compile(r"^(?P<seq>[A-Za-z_]\w*)\[(?P<r>[A-Za-z_]\w*)\]\[(?P<c>[A-Za-z_]\w*)\]$")
DRAWINGS = ("grid", "table", "graph", "forest", "intervals")  # options that name a variable and how to draw it
ABOUT = ("marks", "shade", "values", "labels")  # options of the form name[a,b]: more about a drawn variable


class LessonError(ValueError):
    pass


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    module: str  # folder name, e.g. "03_hashing"
    path: Path
    minutes: int
    tier: str
    requires: tuple[str, ...]
    leads_to: tuple[str, ...]
    summary: str
    blocks: tuple[dict, ...]
    kind: str = "lesson"  # "lesson" | "lab"
    companions: tuple[tuple[str, tuple[dict, ...]], ...] = ()  # (language, blocks) for each companion file

    @property
    def relpath(self) -> str:
        return str(self.path.relative_to(ROOT)) if self.path.is_relative_to(ROOT) else str(self.path)

    def questions(self) -> list[dict]:
        """The questions that come back in reviews: predict, quiz, explain."""
        return [b for b in self.blocks if b["kind"] in QUESTION_KINDS]

    def graded(self) -> list[dict]:
        """Everything that must be resolved before the lesson is done: the questions and the by-hand exercises."""
        return [b for b in self.blocks if b["kind"] in GRADED_KINDS]

    def exercises(self, role: str | None = None) -> list[dict]:
        return [b for b in self.blocks if b["kind"] == "exercise" and role in (None, b["role"])]

    def required(self) -> list[dict]:
        """The exercises that must pass before the lesson is done ('write', and the 'build' of a lab)."""
        return [b for b in self.blocks if b["kind"] == "exercise" and b["role"] in REQUIRED_ROLES]

    def shown(self, lang: str) -> tuple[dict, ...]:
        """The blocks as a learner who uses this language sees them: the companion comes before the first exercise,
        or before the heading that introduces it."""
        extra = dict(self.companions).get(lang)
        if not extra:
            return self.blocks
        at = next((i for i, b in enumerate(self.blocks) if b["kind"] == "exercise"), len(self.blocks))
        before = list(self.blocks[:at])
        if before and before[-1]["kind"] == "md":
            text = before[-1]["text"]
            cut = _last_heading(text)
            if cut is not None:  # the heading stays with its exercise
                head = [{**before[-1], "text": text[:cut].rstrip()}] if text[:cut].strip() else []
                rest = {"kind": "md", "text": text[cut:], "key": before[-1]["key"] + "-b", "duplicate": False}
                return (*before[:-1], *head, *extra, rest, *self.blocks[at:])
        return (*before, *extra, *self.blocks[at:])

    def native(self, lang: str) -> dict[str, dict]:
        """The companion's program next to the block it repeats (`like=trace1` on its fence): key of that block ->
        the program's block."""
        out = {}
        for b in dict(self.companions).get(lang, ()):
            target = self.like(b["like"]) if b.get("like") else None
            if target:
                out[target["key"]] = b
        return out

    def like(self, name: str) -> dict | None:
        """The block that `like=` names: "trace1" is the lesson's first trace, "predict3" its third prediction."""
        m = LIKE_RE.fullmatch(name)
        same = [b for b in self.blocks if m and b["kind"] == m["kind"]]
        return same[int(m["n"]) - 1] if m and 0 < int(m["n"]) <= len(same) else None

    def block(self, key: str) -> dict:
        for b in self.blocks:
            if b["key"] == key:
                return b
        raise KeyError(key)


@dataclass(frozen=True)
class Module:
    id: str  # folder name
    title: str
    summary: str
    optional_for: tuple[str, ...]  # learner levels that may skip this module
    intro: str
    lessons: tuple[Lesson, ...]
    part: str = "algorithms"  # which half of the course it belongs to: a key of PARTS
    placement: tuple[dict, ...] = ()  # quiz and predict blocks of placement.md
    patterns: tuple[dict, ...] = ()  # pattern blocks of patterns.md; each has "lesson": the lesson it belongs to
    lang: str | None = None  # shown only to learners who use this language
    optional_in: tuple[str, ...] = ()  # languages whose learners may pass over this module

    def passed_over(self, level: str, lang: str, knows: str | None = None) -> bool:
        """May a learner of this level, who uses this language, leave the module out?"""
        if lang in self.optional_in:
            return True
        if self.lang == lang or self.optional_for:  # a module on a language itself: what the learner said about it counts
            if knows is not None:
                return knows == "used"
        return level in self.optional_for


@dataclass(frozen=True)
class Course:
    modules: tuple[Module, ...]
    problems: tuple[str, ...]

    @property
    def lessons(self) -> tuple[Lesson, ...]:
        return tuple(lesson for m in self.modules for lesson in m.lessons)

    def find(self, lesson_id: str) -> Lesson:
        for lesson in self.lessons:
            if lesson.id == lesson_id:
                return lesson
        raise KeyError(lesson_id)

    def for_lang(self, lang: str) -> Course:
        """The course without the modules that belong to another language."""
        return Course(tuple(m for m in self.modules if m.lang in (None, lang)), self.problems)

    def parts(self) -> list[str]:
        """The parts of the course that have modules, in course order."""
        return list(dict.fromkeys(m.part for m in self.modules))

    def module(self, module_id: str) -> Module:
        for m in self.modules:
            if m.id == module_id:
                return m
        raise KeyError(module_id)


# ----------------------------------------------------------------------------- parsing


def _front_matter(text: str, where: str) -> tuple[dict, list[str]]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not lines or lines[0].strip() != "+++":
        raise LessonError(f"{where}: must start with a '+++' header block")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "+++"), None)
    if end is None:
        raise LessonError(f"{where}: the '+++' header block is never closed")
    try:
        meta = tomllib.loads("\n".join(lines[1:end]))
    except tomllib.TOMLDecodeError as exc:
        raise LessonError(f"{where}: the header is not valid TOML: {exc}") from exc
    return meta, lines[end + 1 :]


def _fence_end(lines: list[str], i: int) -> int | None:
    """Index of the line that closes the code fence opened on line i."""
    m = FENCE_RE.match(lines[i])
    assert m is not None
    ch, n = m["fence"][0], len(m["fence"])
    for j in range(i + 1, len(lines)):
        s = lines[j].strip()
        if len(s) >= n and set(s) == {ch}:
            return j
    return None


def _text(lines: list[str]) -> str:
    return "\n".join(lines).strip("\n").rstrip()


def _code(lines: list[str]) -> str:
    return textwrap.dedent("\n".join(lines)).strip("\n")


def _last_heading(text: str) -> int | None:
    """Where the last `##` or `###` heading outside code fences starts, if nothing but text follows it."""
    at, fenced, pos = None, False, 0
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and re.match(r"#{2,3} ", line):
            at = pos
        pos += len(line) + 1
    return at


def fence_lang(info: str) -> str:
    """The language of a code fence that holds a program: "python" unless it says cpp or rust."""
    first = (info.split() or [""])[0].lower()
    return langs.ALIASES.get(first, first) if langs.ALIASES.get(first, first) in langs.LANGS else langs.PYTHON


def _code_lang(body: list[str]) -> str:
    """The language of the first code fence of a block."""
    return next((fence_lang(m["info"]) for line in body if (m := FENCE_RE.match(line))), langs.PYTHON)


def _first_fence(body: list[str], where: str) -> tuple[list[str], str, list[str]]:
    for i, line in enumerate(body):
        if FENCE_RE.match(line):
            j = _fence_end(body, i)
            if j is None:
                raise LessonError(f"{where}: a code fence is never closed")
            return body[:i], _code(body[i + 1 : j]), body[j + 1 :]
    raise LessonError(f"{where}: needs a ```python code block")


def _split_rule(body: list[str]) -> tuple[list[str], list[str]]:
    """Split at the first line that is exactly '---' (outside code fences)."""
    i = 0
    while i < len(body):
        if FENCE_RE.match(body[i]):
            j = _fence_end(body, i)
            i = (j if j is not None else len(body)) + 1
            continue
        if body[i].strip() == "---":
            return body[:i], body[i + 1 :]
        i += 1
    return body, []


def _quiz(body: list[str], where: str) -> dict:
    prompt: list[str] = []
    options: list[dict] = []
    explain: list[str] = []
    stage = "prompt"
    for line in body:
        if stage == "explain":
            explain.append(line)
            continue
        m = OPTION_RE.match(line)
        if m:
            stage = "options"
            options.append({"correct": m["mark"].lower() == "x", "raw": m["text"]})
        elif stage == "prompt":
            prompt.append(line)
        elif line.strip() == "---":
            stage = "explain"
        elif line.strip() and line[:1] in " \t":
            options[-1]["raw"] += " " + line.strip()
        elif line.strip():
            raise LessonError(f"{where}: text after the options must follow a '---' line")
    for o in options:
        text, _, feedback = o.pop("raw").partition(" :: ")
        o["text"], o["feedback"] = text.strip(), feedback.strip()
    return {"kind": "quiz", "prompt": _text(prompt), "options": options, "explain": _text(explain)}


def _trace_options(args: str, where: str, hand: bool = False) -> dict:
    """span=nums[lo..hi] (shade lo to hi, both included; with ':' hi is excluded), mark=nums[i,j] (draw i and j as
    positions in nums), stack=st, queue=q (label the ends), heap=h (draw the list h as a tree as well: the
    children of cell i are cells 2i+1 and 2i+2), calls=f,g (draw the tree of the calls of f and g), hide=a,b
    (leave these variables out). A hand block has, in place of hide, show=a,b (the variables that are drawn) and
    keep=c (not drawn itself, but the nodes it reaches are).

    Drawings of whole variables: grid=g (a list of rows as a grid), table=dp (a list, or a grid, that also shows
    which cells the next line reads and writes), graph=adj (a dict or list of neighbours as nodes and edges),
    forest=parent (a list of parents as trees), intervals=xs (pairs as bars on one scale). More about a drawn
    variable: cell=g[r][c] (a position in a grid), shade=g[seen,queue] (the cells or nodes these collections
    hold), values=adj[dist] (a number at every node), labels=dp[a,b] (the letters of a beside the rows and of b
    above the columns)."""
    out: dict = {"spans": [], "marks": {}, "stack": [], "queue": [], "hide": [], "heap": [], "calls": [], "show": [], "keep": []}
    out.update({name: [] for name in DRAWINGS})
    out.update({"cells": {}, "shade": {}, "values": {}, "labels": {}})
    lists = ("stack", "queue", "heap", "calls") + DRAWINGS + (("show", "keep") if hand else ("hide",))
    about = {"mark": "marks", "shade": "shade", "values": "values", "labels": "labels"}
    for part in args.split():
        name, eq, value = part.partition("=")
        if name == "span" and (m := SPAN_RE.match(value)):
            out["spans"].append({"seq": m["seq"], "from": m["a"], "to": m["b"], "inclusive": m["sep"] == ".."})
        elif name in about and (m := MARK_RE.match(value)):
            names = out[about[name]].setdefault(m["seq"], [])
            # labels= is read by position (rows, then columns), so the same name may stand twice: labels=dp[s,s]
            names.extend(n for n in m["names"].split(",") if name == "labels" or n not in names)
        elif name == "cell" and (m := CELL_RE.match(value)):
            pairs = out["cells"].setdefault(m["seq"], [])
            if [m["r"], m["c"]] not in pairs:
                pairs.append([m["r"], m["c"]])
        elif name in lists and NAMES_RE.match(value):
            out[name].extend(n for n in value.split(",") if n not in out[name])
        else:
            raise LessonError(
                f"{where}: cannot read the option {part!r}; known: span=nums[lo..hi], span=nums[lo:hi], "
                f"mark=nums[i,j], stack=name, queue=name, heap=name, calls=function, grid=name, cell=g[r][c], "
                f"shade=g[seen], table=name, labels=dp[a,b], graph=name, values=adj[dist], forest=name, "
                f"intervals=name, {'show=a,b, keep=c' if hand else 'hide=a,b'}"
            )
    return out


def _container(kind: str, args: str, body: list[str], where: str) -> dict:
    if kind in ("trace", "hand"):
        if _code_lang(body) != langs.PYTHON:
            raise LessonError(f"{where}: only Python programs can be stepped through")
        before, code, after = _first_fence(body, where)
        return {
            "kind": kind,
            "prompt": _text(before),
            "code": code,
            "explain": _text(after),
            "options": _trace_options(args, where, hand=kind == "hand"),
        }
    if kind == "pattern":
        if not ID_RE.match(args):
            raise LessonError(f"{where}: write '::: pattern <lesson id>'")
        return {**_quiz(body, where), "kind": "pattern", "lesson": args}
    if kind == "predict":
        before, code, after = _first_fence(body, where)
        return {"kind": kind, "prompt": _text(before) or "What does this print?", "code": code, "lang": _code_lang(body), "explain": _text(after)}
    if kind == "arrange":
        before, code, after = _first_fence(body, where)
        lines = [line.rstrip() for line in code.split("\n") if line.strip()]
        prompt = _text(before) or "Put the lines in the right order."
        return {"kind": kind, "prompt": prompt, "code": "\n".join(lines), "lang": _code_lang(body), "lines": lines, "explain": _text(after)}
    if kind == "quiz":
        return _quiz(body, where)
    if kind == "explain":
        prompt, model = _split_rule(body)
        return {"kind": kind, "prompt": _text(prompt), "model": _text(model)}
    if kind == "exercise":
        parts = args.split()
        if len(parts) != 2 or parts[1] not in ROLES:
            raise LessonError(f"{where}: write '::: exercise <id> <{'|'.join(ROLES)}>'")
        return {"kind": kind, "id": parts[0], "role": parts[1], "text": _text(body)}
    if kind == "note":
        return {"kind": kind, "title": args or "Note", "text": _text(body)}
    raise LessonError(f"{where}: unknown block '::: {kind}' (known: {', '.join(CONTAINERS)})")


def _key_source(b: dict) -> str:
    kind = b["kind"]
    if kind == "predict":
        return b["code"] + "\0" + b["prompt"]
    if kind == "quiz":
        return b["prompt"] + "\0" + "\0".join(o["text"] for o in b["options"])
    if kind in ("arrange", "run", "trace"):
        return b["code"]
    if kind == "hand":
        return b["code"] + "\0" + b["prompt"]
    if kind == "pattern":
        return b["prompt"] + "\0" + "\0".join(o["text"] for o in b["options"])
    if kind == "explain":
        return b["prompt"]
    if kind == "exercise":
        return b["id"]
    return b.get("title", "") + "\0" + b.get("text", "")


def parse_body(lines: list[str], where: str) -> list[dict]:
    blocks: list[dict] = []
    md: list[str] = []

    def flush() -> None:
        if any(line.strip() for line in md):
            blocks.append({"kind": "md", "text": _text(md)})
        md.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        fence = FENCE_RE.match(line)
        if fence:
            j = _fence_end(lines, i)
            if j is None:
                raise LessonError(f"{where}: the code fence opened on body line {i + 1} is never closed")
            if "run" in fence["info"].split()[1:]:
                flush()
                like = next((w[5:] for w in fence["info"].split()[1:] if w.startswith("like=")), None)
                blocks.append(
                    {"kind": "run", "code": _code(lines[i + 1 : j]), "lang": fence_lang(fence["info"])} | ({"like": like} if like else {})
                )
            else:
                md.extend(lines[i : j + 1])
            i = j + 1
            continue
        opened = OPEN_RE.match(line)
        if opened:
            j = i + 1
            while True:
                if j >= len(lines):
                    raise LessonError(f"{where}: '::: {opened['kind']}' on body line {i + 1} is never closed with ':::'")
                if FENCE_RE.match(lines[j]):
                    end = _fence_end(lines, j)
                    if end is None:
                        raise LessonError(f"{where}: a code fence inside '::: {opened['kind']}' is never closed")
                    j = end + 1
                    continue
                if CLOSE_RE.match(lines[j]):
                    break
                if OPEN_RE.match(lines[j]):
                    raise LessonError(f"{where}: blocks cannot be nested (body line {j + 1})")
                j += 1
            flush()
            blocks.append(_container(opened["kind"], opened["args"], lines[i + 1 : j], f"{where} ('::: {opened['kind']}')"))
            i = j + 1
            continue
        if CLOSE_RE.match(line):
            raise LessonError(f"{where}: ':::' on body line {i + 1} closes nothing")
        md.append(line)
        i += 1
    flush()

    seen: dict[str, int] = {}
    for b in blocks:
        key = hashlib.sha1((b["kind"] + "\0" + _key_source(b)).encode()).hexdigest()[:10]
        n = seen.get(key, 0)
        seen[key] = n + 1
        b["key"] = key if n == 0 else f"{key}-{n}"
        b["duplicate"] = n > 0
    return blocks


def _strings(value, where: str, name: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise LessonError(f"{where}: '{name}' must be a list of strings")
    return tuple(value)


def parse_lesson(path: Path) -> Lesson:
    where = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    meta, body = _front_matter(path.read_text(), where)
    for name, kind in (("id", str), ("title", str), ("minutes", int), ("summary", str)):
        if not isinstance(meta.get(name), kind) or isinstance(meta.get(name), bool):
            raise LessonError(f"{where}: the header needs {name} = <{kind.__name__}>")
    if not ID_RE.match(meta["id"]):
        raise LessonError(f"{where}: id {meta['id']!r} must be lowercase letters followed by 1-2 digits, e.g. hash1")
    tier = meta.get("tier", "core")
    if tier not in TIERS:
        raise LessonError(f"{where}: tier must be one of {', '.join(TIERS)}")
    kind = meta.get("kind", "lesson")
    if kind not in LESSON_KINDS:
        raise LessonError(f"{where}: kind must be one of {', '.join(LESSON_KINDS)}")
    unknown = set(meta) - {"id", "title", "minutes", "summary", "tier", "requires", "leads_to", "kind"}
    if unknown:
        raise LessonError(f"{where}: unknown header field(s): {', '.join(sorted(unknown))}")
    return Lesson(
        id=meta["id"],
        title=meta["title"].strip(),
        module=path.parent.name,
        path=path,
        minutes=meta["minutes"],
        tier=tier,
        requires=_strings(meta.get("requires"), where, "requires"),
        leads_to=_strings(meta.get("leads_to"), where, "leads_to"),
        summary=meta["summary"].strip(),
        blocks=tuple(parse_body(body, where)),
        kind=kind,
    )


def _module_questions(folder: Path, name: str, kinds: tuple[str, ...], problems: list[str]) -> tuple[dict, ...]:
    """The blocks of a module's placement.md or patterns.md (plain text between the blocks is for authors)."""
    path = folder / name
    if not path.exists():
        return ()
    where = f"learn/{folder.name}/{name}"
    try:
        blocks = parse_body(path.read_text().replace("\r\n", "\n").replace("\r", "\n").split("\n"), where)
    except LessonError as exc:
        problems.append(str(exc))
        return ()
    out = []
    for b in blocks:
        if b["kind"] == "md":
            continue
        if b["kind"] not in kinds:
            allowed = " and ".join(f"'::: {k}'" for k in kinds)
            problems.append(f"{where}: only {allowed} blocks belong in this file, found '::: {b['kind']}'")
            continue
        out.append(b)
    return tuple(out)


def _companion(path: Path, problems: list[str]) -> tuple[dict, ...]:
    where = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    try:
        blocks = parse_body(path.read_text().replace("\r\n", "\n").replace("\r", "\n").split("\n"), where)
    except LessonError as exc:
        problems.append(str(exc))
        return ()
    for b in blocks:
        if b["kind"] not in COMPANION_KINDS:
            problems.append(f"{where}: '::: {b['kind']}' does not belong in a companion file (only text, runnable programs and notes)")
    return tuple(b for b in blocks if b["kind"] in COMPANION_KINDS)


def _parse_module(folder: Path, problems: list[str]) -> Module:
    where = f"learn/{folder.name}/README.md"
    title = folder.name.split("_", 1)[1].replace("_", " ").capitalize()
    summary, optional_for, intro, part = "", (), "", next(iter(PARTS))
    lang, optional_in = None, ()
    readme = folder / "README.md"
    if not readme.exists():
        problems.append(f"{where}: missing (a module needs a README.md with a '+++' header: title, summary)")
    else:
        try:
            meta, body = _front_matter(readme.read_text(), where)
            title = str(meta.get("title") or title).strip()
            summary = str(meta.get("summary") or "").strip()
            optional_for = _strings(meta.get("optional_for"), where, "optional_for")
            bad = [lv for lv in optional_for if lv not in LEVELS]
            if bad:
                raise LessonError(f"{where}: optional_for has unknown level(s) {bad}; known: {', '.join(LEVELS)}")
            part = str(meta.get("part") or part)
            if part not in PARTS:
                raise LessonError(f"{where}: part = {part!r} is not one of: {', '.join(PARTS)}")
            lang = meta.get("lang")
            optional_in = _strings(meta.get("optional_in"), where, "optional_in")
            unknown = [x for x in (*optional_in, *([lang] if lang is not None else [])) if x not in langs.LANGS]
            if unknown:
                lang, optional_in = None, ()
                raise LessonError(f"{where}: unknown language(s) {unknown}; known: {', '.join(langs.LANGS)}")
            intro = _text(body)
        except LessonError as exc:
            problems.append(str(exc))
    lessons: list[Lesson] = []
    companions: dict[str, list[tuple[str, tuple[dict, ...]]]] = {}
    for path in sorted(folder.glob("*.md")):
        if m := COMPANION_RE.match(path.name):
            companions.setdefault(m["stem"], []).append((m["lang"], _companion(path, problems)))
    for path in sorted(folder.glob("*.md")):
        if path.name in MODULE_FILES or COMPANION_RE.match(path.name):
            continue
        if not LESSON_FILE_RE.match(path.name):
            problems.append(f"learn/{folder.name}/{path.name}: lesson files are named <nn>_<slug>.md")
            continue
        try:
            lessons.append(replace(parse_lesson(path), companions=tuple(companions.pop(path.stem, ()))))
        except LessonError as exc:
            problems.append(str(exc))
            companions.pop(path.stem, None)
    problems.extend(f"learn/{folder.name}/{stem}.*.md: there is no lesson {stem}.md" for stem in companions)
    placement = _module_questions(folder, "placement.md", ("quiz", "predict"), problems)
    patterns = _module_questions(folder, "patterns.md", ("pattern",), problems)
    return Module(folder.name, title, summary, optional_for, intro, tuple(lessons), part if part in PARTS else next(iter(PARTS)), placement, patterns, lang, optional_in)


_cache: tuple[tuple, Course] | None = None


def load_course() -> Course:
    """The modules and lessons under learn/, in course order (re-read when a file changes)."""
    global _cache
    folders = sorted(p for p in LEARN.iterdir() if p.is_dir() and MODULE_RE.match(p.name)) if LEARN.is_dir() else []
    files = [f for folder in folders for f in sorted(folder.glob("*.md"))]
    signature = tuple((str(f), f.stat().st_mtime_ns) for f in files)
    if _cache is not None and _cache[0] == signature:
        return _cache[1]
    problems: list[str] = []
    modules = [_parse_module(folder, problems) for folder in folders]
    seen: dict[str, Lesson] = {}
    kept: list[Module] = []
    for m in modules:
        unique = []
        for lesson in m.lessons:
            if lesson.id in seen:
                problems.append(f"duplicate lesson id {lesson.id!r}: {seen[lesson.id].relpath} and {lesson.relpath}")
                continue
            seen[lesson.id] = lesson
            unique.append(lesson)
        kept.append(replace(m, lessons=tuple(unique)))
    course = Course(tuple(kept), tuple(problems))
    _cache = (signature, course)
    return course


# ----------------------------------------------------------------------------- helpers shared with learning.py


def arrange_order(block: dict) -> list[int]:
    """The shuffled order in which an arrange block shows its lines: stable for a block, never the solution."""
    n = len(block["lines"])
    order = list(range(n))
    rng = random.Random(block["key"])
    for _ in range(20):
        rng.shuffle(order)
        if [block["lines"][i] for i in order] != block["lines"]:
            return order
    return order[1:] + order[:1]


def normalise_output(text: str) -> str:
    """How printed output is compared with a prediction: ignore trailing spaces and blank lines at the ends."""
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def loose_output(text: str) -> str:
    """Output with the differences that do not matter removed: spacing around brackets and commas, quote style."""
    lines = []
    for line in normalise_output(text).splitlines():
        line = re.sub(r"\s+", " ", line.strip()).replace('"', "'")
        lines.append(re.sub(r" ?([,:()\[\]{}]) ?", r"\1", line))
    return "\n".join(lines)


def python_fences(text: str) -> list[str]:
    """The code of every fence tagged python (or py) in a piece of Markdown."""
    return [code for info, code in fences(text) if info and info[0].lower() in ("python", "py")]


def fences(text: str) -> list[tuple[list[str], str]]:
    """Every code fence of a piece of Markdown: the words behind the backticks, and the code."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        j = _fence_end(lines, i)
        if j is None:
            break
        out.append((m["info"].split(), _code(lines[i + 1 : j])))
        i = j + 1
    return out


# ----------------------------------------------------------------------------- validation (gym.py selfcheck)


def _compiles(code: str) -> str | None:
    try:
        compile(code, "<lesson>", "exec")
    except SyntaxError as exc:
        return f"line {exc.lineno}: {exc.msg}"
    return None


def _selected(lesson: Lesson, filters) -> bool:
    return not filters or any(f in ("learn", lesson.id) or f in lesson.relpath for f in filters)


_LIST_START = re.compile(r"^(?:1[.)]|[-*+]) \S")
_LIST_ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*+]) ")


def stray_list_lines(prose: str) -> list[str]:
    """Lines that Markdown turns into a list although they stand in the middle of a wrapped paragraph."""
    out: list[str] = []
    fenced = False
    prev = ""
    for line in prose.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            prev = ""
            continue
        inside_paragraph = prev.strip() and not _LIST_ITEM.match(prev) and not prev.startswith((" ", "\t", "|", "#"))
        if not fenced and inside_paragraph and _LIST_START.match(line):
            out.append(line.strip())
        prev = line
    return out


MAX_CODE_WIDTH = 100  # longer lines scroll sideways in the lesson column


def long_code_lines(prose: str, code: str = "") -> list[str]:
    """Lines of code or of a fenced block that are too wide for the lesson column."""
    out = [line for line in code.splitlines() if len(line) > MAX_CODE_WIDTH]
    fenced = False
    for line in prose.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced and len(line) > MAX_CODE_WIDTH:
            out.append(line)
    return out


def _check_block(b: dict, at: str, problems: list[str], warnings: list[str], jobs: list[tuple[str, dict]]) -> None:
    """Everything that can be said about a block without the lesson around it; code to run is queued in `jobs`."""
    kind = b["kind"]
    prose = " \n".join(str(b.get(k, "")) for k in ("text", "prompt", "explain", "model"))
    for code in python_fences(prose):
        err = _compiles(code)
        if err:
            problems.append(f"{at}: a ```python block is not valid Python ({err}); tag fragments as ```text")
    for info, code in fences(prose):
        if info and info[0].lower() != "text" and fence_lang(info[0]) in langs.COMPILED:
            jobs.append((at, {"kind": "fence", "code": code, "lang": fence_lang(info[0]), "info": info[1:]}))
    for line in long_code_lines(prose, str(b.get("code", ""))):
        warnings.append(
            f"{at}: a code or diagram line is {len(line)} characters wide ({line.strip()[:30]!r}...); "
            f"keep them within {MAX_CODE_WIDTH} so that the block does not scroll sideways"
        )
    for k in ("text", "prompt", "explain", "model"):
        for line in stray_list_lines(str(b.get(k, ""))):
            warnings.append(
                f"{at}: the line {line[:40]!r} starts a list in the middle of a paragraph; "
                "put an empty line before a real list, or move the words so the line starts differently"
            )
    if kind in ("quiz", "pattern"):
        if not b["prompt"]:
            problems.append(f"{at}: the question is missing")
        if len(b["options"]) < (3 if kind == "pattern" else 2):
            problems.append(f"{at}: needs at least {'three' if kind == 'pattern' else 'two'} options ('- [ ] text :: feedback')")
        if sum(o["correct"] for o in b["options"]) != 1:
            problems.append(f"{at}: exactly one option must be marked '- [x]'")
        if any(not o["text"] or not o["feedback"] for o in b["options"]):
            problems.append(f"{at}: every option needs text and feedback ('- [ ] text :: feedback')")
    elif kind == "explain":
        if not b["prompt"] or not b["model"]:
            problems.append(f"{at}: needs a prompt, a '---' line and a model answer")
    elif kind in ("run", "predict", "arrange", "trace", "hand"):
        err = _compiles(b["code"]) if b.get("lang", langs.PYTHON) == langs.PYTHON else None  # others: when they run
        if err:
            problems.append(f"{at}: the code is not valid Python ({err})")
            return
        if kind == "arrange" and not 3 <= len(b["lines"]) <= 14:
            problems.append(f"{at}: use 3 to 14 lines (it has {len(b['lines'])})")
        if kind == "arrange" and max(map(len, b["lines"])) > MAX_ARRANGE_WIDTH:
            problems.append(f"{at}: keep every line within {MAX_ARRANGE_WIDTH} characters, so it fits on one row")
        if kind == "arrange" and len(set(b["lines"])) < len(b["lines"]):
            problems.append(f"{at}: two lines are identical; make each line distinct")
        if kind == "hand":
            moves, bad = tracer.act_markers(b["code"])
            problems.extend(f"{at}: {p}" for p in bad)
            if tracer.ask_markers(b["code"]):
                problems.append(f"{at}: a by-hand exercise asks for moves ('#! pick ...'), not for values ('#?')")
            if not moves and not bad:
                problems.append(f"{at}: needs at least one line that ends in a move: '#! pick node', '#! swap h[i], h[j]', '#! link a -> b'")
            verbs = sorted({m["verb"] for m in moves.values()})
            if len(verbs) > 1:
                problems.append(f"{at}: mixes {' and '.join(verbs)} moves; a by-hand exercise has one kind of move (make it two blocks)")
            if not b["options"]["show"]:
                problems.append(f"{at}: say what is drawn: '::: hand show=<variable>[,<variable>]'")
            if not b["prompt"]:
                problems.append(f"{at}: the task is missing (the learner never sees the program)")
            if bad or not moves or not b["options"]["show"]:
                return
        if kind == "trace":
            if tracer.act_markers(b["code"])[0]:
                problems.append(f"{at}: '#!' moves belong in a '::: hand' block")
            for line, expr in tracer.ask_markers(b["code"]).items():
                if not expr:
                    problems.append(f"{at}: the '#?' comment on line {line} needs an expression to ask for, e.g. '#? lo'")
                    return
                try:
                    compile(expr, "<ask>", "eval")
                except SyntaxError:
                    problems.append(f"{at}: '#? {expr}' on line {line} is not a Python expression")
                    return
            wide = max(map(len, tracer.display_code(b["code"]).splitlines()), default=0)
            if wide > MAX_TRACE_WIDTH:
                warnings.append(
                    f"{at}: the longest line is {wide} characters; within {MAX_TRACE_WIDTH} the code fits next to the "
                    "drawing of its variables"
                )
        jobs.append((at, b))


def _run_checks(at: str, b: dict) -> list[str]:
    """Run the code of a run, predict or arrange block and check what it prints."""
    kind, code, lang = b["kind"], b["code"], b.get("lang", langs.PYTHON)
    if kind == "fence":
        from gymlib.bridge import program

        wrong = program.fence_problem(code, lang, b["info"])
        return [f"{at}: a ```{lang} block: {wrong}"] if wrong else []
    first = run_snippet(code, VALIDATION_TIMEOUT_S, hash_seed="1", lang=lang)
    if first["timed_out"]:
        return [f"{at}: did not finish within {VALIDATION_TIMEOUT_S:.0f} s"]
    if not first["ok"]:
        last = first["error"].strip().splitlines()[-1] if first["error"].strip() else "error"
        if lang != langs.PYTHON:
            return [f"{at}: the {langs.LANGS[lang].name} program fails: {first['error'].strip()[:600]}"]
        return [f"{at}: the code raises ({last}); catch the exception and print it if that is the point"]
    if kind == "run":
        return _same_as_python(at, b, first["stdout"]) if "python" in b else []
    out = normalise_output(first["stdout"])
    if not out:
        return [f"{at}: the code prints nothing, so there is nothing to predict or compare"]
    found = []
    if kind == "predict" and "Warning: " in out:
        found.append(f"{at}: a warning is part of what it prints; silence it (np.seterr, warnings.simplefilter) or avoid it")
    if kind == "predict" and len(out.splitlines()) > MAX_PREDICT_LINES:
        found.append(f"{at}: prints {len(out.splitlines())} lines; keep predictions to {MAX_PREDICT_LINES} lines or fewer")
    second = run_snippet(code, VALIDATION_TIMEOUT_S, hash_seed="2", lang=lang)
    if normalise_output(second["stdout"]) != out:
        found.append(f"{at}: the output changes between runs (set order, hashing, time or randomness)")
    return found


def language_free(text: str) -> str:
    """Output with the ways languages write the same value made equal: True and true, None and nullptr."""
    text = re.sub(r"\b(?:nullptr|nullopt|none|null)\b", "none", loose_output(text).lower())
    return re.sub(r"\bsome\((-?[\w.']+)\)", r"\1", text)


def _same_as_python(at: str, b: dict, out: str) -> list[str]:
    """A companion's program must print what the program of the lesson prints that it repeats (`like=`)."""
    ran = run_snippet(b["python"], VALIDATION_TIMEOUT_S)
    if ran["ok"] and normalise_output(ran["stdout"]) and language_free(ran["stdout"]) == language_free(out):
        return []
    return [f"{at}: prints {normalise_output(out)[:200]!r}, but {b['like']} of the lesson prints {normalise_output(ran['stdout'])[:200]!r}"]


def _recorded(at: str, b: dict) -> tuple[dict, list[str]]:
    """The recorded run of a trace or hand block, and what is wrong with it if it cannot be used at all."""
    first = tracer.trace_snippet(b["code"], VALIDATION_TIMEOUT_S, hash_seed="1")
    if first["timed_out"]:
        return first, [f"{at}: did not finish within {VALIDATION_TIMEOUT_S:.0f} s"]
    if first["truncated"]:
        return first, [f"{at}: runs for more than {tracer.MAX_STEPS} steps; use a smaller input"]
    if not first["ok"]:
        last = first["error"].strip().splitlines()[-1] if first["error"].strip() else "error"
        return first, [f"{at}: the code raises ({last}); catch the exception and print it if that is the point"]
    return first, []


def _option_names(at: str, b: dict, steps: list[dict]) -> list[str]:
    """Options that name something the program never has, or a variable that cannot be drawn the way they ask."""
    found = []
    names = {name for s in steps for f in s["frames"] for name, _ in f["vars"]}
    opts = b["options"]
    used = set(opts["stack"]) | set(opts["queue"]) | set(opts["hide"]) | set(opts["heap"]) | set(opts["show"]) | set(opts["keep"])
    for kind in DRAWINGS:
        used |= set(opts[kind])
    for span in opts["spans"]:
        used |= {span["seq"], span["from"], span["to"]}
    for kind in ABOUT:
        for seq, more in opts[kind].items():
            used |= {seq, *more}
    for seq, pairs in opts["cells"].items():
        used |= {seq, *(n for pair in pairs for n in pair)}
    for name in sorted(used - names):
        found.append(f"{at}: an option names `{name}`, which is never a variable of this program")
    functions = {f["name"] for s in steps for f in s["frames"]}
    for name in opts["calls"]:
        if name not in functions:
            found.append(f"{at}: calls={name}: the program never calls a function `{name}`")
    if opts["calls"] and len(tracer.call_tree(steps, opts["calls"])) > MAX_CALLS:
        found.append(f"{at}: the drawing of the calls would have more than {MAX_CALLS} calls; use a smaller input")
    return found + _drawing_checks(at, opts, steps, names)


def _drawing_checks(at: str, opts: dict, steps: list[dict], names: set[str]) -> list[str]:
    """grid=, table=, graph=, forest= and intervals= name a variable that can be drawn that way and is small
    enough; cell=, shade=, values= and labels= go with a variable that one of them draws."""
    found = []
    grids = set(opts["grid"]) | set(opts["table"])
    grids |= set(tracer.array_names(steps))  # arrays are drawn as cells without an option
    homes = {"cells": grids, "shade": grids | set(opts["graph"]), "values": set(opts["graph"]) | set(opts["forest"]), "labels": set(opts["table"]) | set(tracer.array_names(steps))}
    needs = {"cells": "grid= or table=", "shade": "grid=, table= or graph=", "values": "graph= or forest=", "labels": "table="}
    option = {"cells": "cell", "shade": "shade", "values": "values", "labels": "labels"}
    for kind, home in homes.items():
        for seq in opts[kind]:
            if seq not in home:
                found.append(f"{at}: {option[kind]}={seq}[...] needs `{seq}` to be drawn with {needs[kind]}")
    for seq, more in opts["labels"].items():
        if len(more) > 2:
            found.append(f"{at}: labels={seq}[...] takes one name (a list) or two (rows, then columns)")
    told: set[str] = set()

    def bad(name: str, text: str) -> None:
        if name not in told:
            told.add(name)
            found.append(f"{at}: `{name}` {text}")

    drawn = {name: kind for kind in DRAWINGS for name in opts[kind] if name in names}
    for step in steps:
        for f in step["frames"]:
            for name, e in f["vars"]:
                kind = drawn.get(name)
                if name in told or name in opts["hide"] or (opts["show"] and name not in opts["show"]) or e["t"] == "NoneType":
                    continue
                if e["t"] == "array":
                    shape, text = e["shape"], tracer.shape_text(e)
                    if kind in ("graph", "forest", "intervals"):
                        bad(name, f"is an array; {kind}= draws Python lists and dicts")
                    elif kind and "items" not in e and shape:
                        bad(name, f"has shape {text}: only arrays of at most {tracer.MAX_CELLS} cells and four axes show their values")
                    elif "items" in e and (shape[-1] > (MAX_ARRAY_COLS if len(shape) > 1 else MAX_ARRAY_CELLS) or math.prod(shape[:-1]) > MAX_ARRAY_ROWS):
                        bad(name, f"has shape {text}, too large to draw next to the code: keep it within {MAX_ARRAY_ROWS} rows in all and {MAX_ARRAY_COLS} columns ({MAX_ARRAY_CELLS} cells for one axis), or hide it")
                    continue
                if kind is None:
                    continue
                rows = tracer.grid_rows(e)
                if kind == "grid" and rows is None:
                    bad(name, f"cannot be drawn as a grid (grid={name}): it must be a list of rows (lists or strings), and it is {tracer.text_of(e, 40)}")
                elif kind == "table" and rows is None and not (e["t"] == "list" and all("items" not in x or x["t"] == "str" for x in e.get("items", []))):
                    bad(name, f"cannot be drawn as a table (table={name}): it must be a list of values or a list of rows")
                elif kind in ("grid", "table") and rows is not None and (len(rows) > MAX_GRID_ROWS or max(len(r) for r in rows) > MAX_GRID_COLS):
                    bad(name, f"is too large to draw as a grid: keep it within {MAX_GRID_ROWS} rows and {MAX_GRID_COLS} columns")
                elif kind == "graph":
                    g = tracer.graph_of(e)
                    if g is None:
                        bad(name, f"cannot be drawn as a graph (graph={name}): write it as a dict from a node to its neighbours, or a list of lists")
                    elif len(g["nodes"]) > MAX_GRAPH_NODES:
                        bad(name, f"has {len(g['nodes'])} nodes; keep a drawn graph within {MAX_GRAPH_NODES}")
                    elif e["t"] == "dict" and any(v not in {tracer._key(k) for k, _ in e["items"]} for _, v, _ in g["edges"]):
                        bad(name, "has a neighbour that is not a key of the dict: give every node its own entry, an empty list if nothing leaves it")
                elif kind == "forest" and not tracer.forest_ok(e):
                    bad(name, f"cannot be drawn as a forest (forest={name}): it must be a list in which cell i holds the parent of i")
                elif kind == "intervals" and not tracer.intervals_ok(e):
                    bad(name, f"cannot be drawn as intervals (intervals={name}): it must be a list of [start, end] pairs of numbers")
                elif kind == "intervals" and e["n"] > MAX_INTERVALS:
                    bad(name, f"holds {e['n']} intervals; keep a drawing of intervals within {MAX_INTERVALS}")
    return found


def _same_twice(at: str, b: dict, first: dict) -> list[str]:
    second = tracer.trace_snippet(b["code"], VALIDATION_TIMEOUT_S, hash_seed="2")
    if second["steps"] != first["steps"] or second["output"] != first["output"]:
        return [f"{at}: the steps change between runs (set order, hashing, time or randomness)"]
    return []


def _hand_checks(at: str, b: dict) -> list[str]:
    """Run the program of a by-hand exercise and check that every move can be made by clicking what is drawn."""
    first, found = _recorded(at, b)
    if found:
        return found
    steps, show, keep = first["steps"], b["options"]["show"], b["options"]["keep"]
    stops = [s for s in steps if "act" in s]
    if not stops:
        return [f"{at}: no line with a '#!' move ever runs"]
    if len(stops) > MAX_HAND_MOVES:
        found.append(f"{at}: asks for {len(stops)} moves; keep a by-hand exercise within {MAX_HAND_MOVES}")
    missing = [name for name in show if name not in {n for n, _ in tracer.hand_state(stops[0], show)["vars"]}]
    if missing:
        found.append(f"{at}: show={','.join(missing)} is not a variable when the first move is due")
    for n, step in enumerate(stops, start=1):
        state = tracer.hand_state(step, show, keep)
        drawn = dict(state["vars"])
        opts = b["options"]
        grids = set(opts["grid"]) | set(opts["table"]) | {name for name, e in drawn.items() if e["t"] == "array" and len(e["shape"]) == 2}
        verb, targets = step["act"]["verb"], step["act"]["targets"]
        where = f"{at}: move {n} (line {step['line']}, {verb})"
        for t in targets:
            seq = t["cell"][0] if "cell" in t else ""
            var = drawn.get(seq)
            # the page draws a list of short lists as rows, and the cells of such rows cannot be clicked
            rows = bool(var) and var["t"] == "list" and bool(var.get("items")) and all(c["t"] in ("list", "tuple", "deque") for c in var["items"])
            if "error" in t:
                found.append(f"{where}: {t['error']}")
            elif "cell" in t and var is None:
                found.append(f"{where}: the cell is in `{seq}`, which is not a variable named in show=")
            elif "cell" in t and len(t["cell"]) == 3:
                if seq not in grids:
                    found.append(f"{where}: a cell `{seq}[row][column]` can be clicked only in a grid; add grid={seq}")
            elif "cell" in t and var["t"] == "dict":
                if seq not in opts["graph"]:
                    found.append(f"{where}: `{seq}` is a dict; its entries can be clicked only as the nodes of a graph (graph={seq})")
            elif "cell" in t and var["t"] == "array" and len(var["shape"]) != 1:
                found.append(f"{where}: `{seq}` has shape {tracer.shape_text(var)}: name one cell of it, `{seq}[row, column]` (arrays with one or two axes only)")
            elif "cell" in t and var["t"] not in ("list", "array"):
                found.append(f"{where}: the cell is in `{seq}`, which is not a list")
            elif "cell" in t and rows and seq not in opts["graph"] and seq not in opts["intervals"]:
                found.append(
                    f"{where}: `{seq}` is a list of lists, and its rows cannot be clicked; use a flat list, click one "
                    f"cell as `{seq}[row][column]` with grid={seq}, or draw it with graph={seq} or intervals={seq}"
                )
            elif "obj" in t and str(t["obj"]) not in state["objs"]:
                found.append(f"{where}: the node cannot be reached from the variables in show= (or keep=), so it is not drawn")
        kinds = ["none" if "none" in t else "cell" if "cell" in t else "obj" for t in targets if "error" not in t]
        if len(kinds) < len(targets):
            continue
        if verb == "pick" and kinds[0] == "none":
            found.append(f"{where}: there is nothing to click, the value is None")
        if verb == "swap" and (kinds[0] != kinds[1] or kinds[0] == "none" or targets[0] == targets[1]):
            found.append(f"{where}: swap needs two different cells or two different nodes")
        if verb == "link" and (kinds[0] != "obj" or kinds[1] == "cell"):
            found.append(f"{where}: link needs a node and then a node or None")
        values = [o["v"] for o in state["objs"].values() if any(name in ("next", "left") for name, _ in o["fields"])]
        twice = sorted({v for v in values if values.count(v) > 1})
        if twice:
            found.append(f"{where}: two nodes show the same value ({', '.join(twice)}); give every node its own, so that a move can be named")
    return found + _option_names(at, b, steps) + _same_twice(at, b, first)


def _trace_checks(at: str, b: dict) -> list[str]:
    """Step through the program of a trace block and check that the result can be shown and its questions asked."""
    first, found = _recorded(at, b)
    if found:
        return found
    steps = first["steps"]
    if len(steps) < 3:
        found.append(f"{at}: has {len(steps)} step(s); there is nothing to step through")
    if len(steps) > MAX_TRACE_STEPS:
        found.append(f"{at}: takes {len(steps)} steps; keep a trace within {MAX_TRACE_STEPS} (a smaller input, fewer rounds)")
    for line, expr in first["markers"].items():
        if not first["hits"].get(line):
            found.append(f"{at}: line {line} ('#? {expr}') never runs, so its question is never asked")
    asks = [s["ask"] for s in steps if "ask" in s]
    for a in asks:
        if "error" in a:
            found.append(f"{at}: '#? {a['expr']}' cannot be answered ({a['error']})")
        elif len(a["text"]) > 40:
            found.append(f"{at}: the answer to '#? {a['expr']}' is {a['text'][:30]!r}...: ask for something short to type")
    if len(asks) > MAX_TRACE_ASKS:
        found.append(f"{at}: stops for {len(asks)} questions; keep it to {MAX_TRACE_ASKS} (fewer '#?' lines)")
    return found + _option_names(at, b, steps) + _same_twice(at, b, first)


def _lab_checks(where: str, ex) -> list[str]:
    """A build-it lab: the exercise lists its steps (STEPS) and every test belongs to one of them."""
    try:
        steps = ex.steps()
    except (ValueError, SyntaxError) as exc:
        return [f"{where}: {exc}"]
    if len(steps) < 3:
        return [f"{where}: {ex.id} needs STEPS = [\"...\", ...] with at least three steps (it has {len(steps)})"]
    found = []
    try:
        tests = [n.name for n in ast.parse(ex.test_path.read_text()).body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]
    except (OSError, SyntaxError) as exc:
        return [f"{where}: cannot read the tests of {ex.id}: {exc}"]
    per_step = {n: 0 for n in range(1, len(steps) + 1)}
    for name in tests:
        m = STEP_TEST_RE.match(name)
        if not m or int(m["n"]) not in per_step:
            found.append(f"{where}: test `{name}` of {ex.id} must be named test_step<N>_..., with N from 1 to {len(steps)}")
        else:
            per_step[int(m["n"])] += 1
    for n, count in per_step.items():
        if not count:
            found.append(f"{where}: step {n} of {ex.id} ({steps[n - 1][:40]!r}) has no test named test_step{n}_...")
    return found


def validate(filters=(), execute: bool = True) -> tuple[list[str], list[str]]:
    """(problems, warnings) for the lessons that match the filters (all of them by default)."""
    course = load_course()
    problems = [p for p in course.problems if not filters or any(f == "learn" or f in p for f in filters)]
    warnings: list[str] = []
    catalog = {e.id: e for e in load_catalog()[0]}
    order = {lesson.id: n for n, lesson in enumerate(course.lessons)}
    tiers = {lesson.id: lesson.tier for lesson in course.lessons}
    home = {lesson.id: m.lang for m in course.modules for lesson in m.lessons}
    owner: dict[str, str] = {}
    jobs: list[tuple[str, dict]] = []

    for module in course.modules:
        if not module.lessons and (not filters or any(f == "learn" or f in module.id for f in filters)):
            warnings.append(f"learn/{module.id}: no lessons yet")
        chosen = not filters or any(f == "learn" or f in f"learn/{module.id}/" for f in filters)
        chosen = chosen or any(_selected(lesson, filters) for lesson in module.lessons)
        if chosen:
            where = f"learn/{module.id}/placement.md"
            if module.lessons and not module.placement:
                warnings.append(f"{where}: no questions for the placement check (two or three '::: quiz' or '::: predict' blocks)")
            if len(module.placement) > MAX_PLACEMENT:
                problems.append(f"{where}: has {len(module.placement)} questions; the placement check takes at most {MAX_PLACEMENT} per module")
            for n, b in enumerate(module.placement, start=1):
                at = f"{where} block {n} ({b['kind']})"
                if b["duplicate"]:
                    problems.append(f"{at}: the same block appears twice")
                _check_block(b, at, problems, warnings, jobs)
            where = f"learn/{module.id}/patterns.md"
            own = {lesson.id for lesson in module.lessons}
            for n, b in enumerate(module.patterns, start=1):
                at = f"{where} block {n} (pattern {b['lesson']})"
                if b["duplicate"]:
                    problems.append(f"{at}: the same block appears twice")
                if b["lesson"] not in own:
                    problems.append(f"{at}: {b['lesson']!r} is not a lesson of this module")
                _check_block(b, at, problems, warnings, jobs)
        for lesson in module.lessons:
            for b in lesson.exercises():
                if b["id"] in owner:
                    problems.append(f"{lesson.relpath}: exercise {b['id']} is already used by lesson {owner[b['id']]}")
                owner.setdefault(b["id"], lesson.id)
            if not _selected(lesson, filters):
                continue
            where = lesson.relpath
            if lesson.id in catalog:
                problems.append(f"{where}: the lesson id {lesson.id!r} is also an exercise id")
            if lesson.minutes <= 0:
                problems.append(f"{where}: minutes must be positive")
            for req in lesson.requires:
                if home.get(req) not in (None, module.lang):
                    problems.append(f"{where}: requires {req!r}, which only learners who use {langs.LANGS[home[req]].name} can see")
                if req not in order:
                    problems.append(f"{where}: requires unknown lesson {req!r}")
                elif order[req] >= order[lesson.id]:
                    problems.append(f"{where}: requires {req!r}, which comes later in the course")
                elif lesson.tier == "core" and tiers[req] == "deep":
                    problems.append(f"{where}: is a core lesson but requires {req!r}, which is tier \"deep\" (a plan may leave that one out)")
            for ex_id in lesson.leads_to:
                if ex_id not in catalog:
                    problems.append(f"{where}: leads_to unknown exercise {ex_id!r}")
                elif catalog[ex_id].is_lesson:
                    problems.append(f"{where}: leads_to must name gym exercises, {ex_id!r} is a lesson exercise")
            if len(lesson.questions()) < 2:
                problems.append(f"{where}: a lesson needs at least two questions (predict, quiz or explain)")
            builds = lesson.exercises("build")
            if lesson.kind == "lab" and len(builds) != 1:
                problems.append(f"{where}: a lab has exactly one '::: exercise <id> build' block (it has {len(builds)})")
            elif lesson.kind != "lab" and builds:
                problems.append(f"{where}: a 'build' exercise belongs in a lab (kind = \"lab\" in the header)")
            elif not lesson.required():
                warnings.append(f"{where}: no 'write' exercise")
            for b in builds:
                if b["id"] in catalog and catalog[b["id"]].is_lesson:
                    problems.extend(_lab_checks(where, catalog[b["id"]]))
            for n, b in enumerate(lesson.blocks, start=1):
                at = f"{where} block {n} ({b['kind']})"
                kind = b["kind"]
                if b["duplicate"] and kind not in ("md", "note", "run"):
                    problems.append(f"{at}: the same block appears twice in this lesson")
                if kind == "pattern":
                    problems.append(f"{at}: '::: pattern' blocks belong in the module's patterns.md, not in a lesson")
                    continue
                _check_block(b, at, problems, warnings, jobs)
                if b.get("lang", langs.PYTHON) != langs.PYTHON and module.lang is None:
                    problems.append(f"{at}: a program in another language belongs in the lesson's companion file")
                if kind == "exercise":
                    ex = catalog.get(b["id"])
                    if ex is None:
                        problems.append(f"{at}: no exercise {b['id']!r} in solutions/")
                    elif not ex.is_lesson:
                        problems.append(f"{at}: {b['id']} is a gym exercise; lessons embed exercises from solutions/learn/")
                    elif ex.group != lesson.module:
                        problems.append(f"{at}: {b['id']} lives in solutions/learn/{ex.group}/, expected {lesson.module}/")

            for lang, blocks in lesson.companions:
                where = lesson.relpath.removesuffix(".md") + f".{lang}.md"
                programs = [b for b in blocks if b["kind"] == "run"]
                if lesson.kind != "lab" and not any(b["lang"] == lang for b in programs):
                    problems.append(f"{where}: needs a runnable program (```{lang} run)")
                elif lesson.kind != "lab" and not any(b.get("like") for b in programs):  # a lab shows no code of what is built
                    problems.append(f"{where}: say which program of the lesson the first one repeats (```{lang} run like=trace1)")
                named = [b["like"] for b in programs if b.get("like")]
                problems.extend(f"{where}: two programs say like={x}" for x in sorted({x for x in named if named.count(x) > 1}))
                for n, b in enumerate(blocks, start=1):
                    at = f"{where} block {n} ({b['kind']})"
                    if b.get("like"):  # it must print the same as the program it repeats
                        target = lesson.like(b["like"])
                        if target is None:
                            problems.append(f"{at}: like={b['like']} names no trace, predict or run block of the lesson (trace1 is its first trace)")
                        else:
                            b = {**b, "python": target["code"]}
                    _check_block(b, at, problems, warnings, jobs)

    if not filters:
        for ex in catalog.values():
            if ex.is_lesson and ex.id not in owner:
                problems.append(f"{ex.id}: lesson exercise that no lesson embeds ('::: exercise {ex.id} ...')")

    missing = set()
    for lang in langs.COMPILED:
        try:
            langs.compiler(lang)
        except langs.ToolchainError:
            missing.add(lang)
            if any(b.get("lang") == lang for _, b in jobs):
                warnings.append(f"the {langs.LANGS[lang].name} code of the lessons was not checked: there is no compiler for it")
    jobs = [job for job in jobs if job[1].get("lang") not in missing]
    if execute and jobs:
        def check(job: tuple[str, dict]) -> list[str]:
            at, b = job
            return {"trace": _trace_checks, "hand": _hand_checks}.get(b["kind"], _run_checks)(at, b)

        with ThreadPoolExecutor(max_workers=8) as pool:
            for found in pool.map(check, jobs):
                problems.extend(found)
    return problems, warnings
