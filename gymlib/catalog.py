"""Discover exercises by scanning solutions/ and parsing each file's header line."""

from __future__ import annotations

import ast
import importlib.util
import re
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

from gymlib.langs import LANGS, PYTHON, choose
from gymlib.langs import parse as parse_lang
from gymlib.loader import ROOT
from gymlib.stubs import make_stub

SOLUTIONS = ROOT / "solutions"
EXERCISES = ROOT / "exercises"
TESTS = ROOT / "tests"

FILE_RE = re.compile(r"^(?P<id>[a-z]+\d{2})_[a-z0-9_]+\.py$")
HEADER_RE = re.compile(
    r"^(?P<id>[a-z]+\d{2}) · (?P<title>.+?)\s+\((?P<difficulty>easy|medium|hard) · (?P<minutes>\d+) min\)\s*$"
)

TRACK_NAMES = {
    "00_python_warmups": "Python warm-ups",
    "01_algorithms": "Algorithms (LeetCode-style)",
    "02_numpy": "NumPy",
    "03_pytorch_basics": "PyTorch basics",
    "04_architectures": "Architectures",
    "05_ssl_world_models": "SSL & world models",
    "06_uncertainty_reliability": "Uncertainty & reliability",
    "07_rl_control": "RL, control & robotics",
    "08_debugging": "Debugging",
    "09_distributed_scale": "Distributed & scale",
    "10_practical_engineering": "Practical engineering",
    "learn": "Lesson exercises",
}

# Exercises that belong to a lesson (learn/<module>/*.md) live in solutions/learn/<module>/. They use the same
# pipeline (stub, tests, hints) but are untimed, never scheduled for a redo, and stay out of mock rounds.
LEARN_TRACK = "learn"


def track_name(track_dir: str) -> str:
    return TRACK_NAMES.get(track_dir, track_dir.split("_", 1)[-1].replace("_", " ").capitalize())


@dataclass(frozen=True)
class Exercise:
    """An exercise in one language. In C++ or Rust the id carries the language ('alg01@cpp'), so everything that is
    filed under the id (passes, clock, redos, attempts, notes) is kept apart from the Python version. The statement
    and the hints always come from the Python solution, the tests are the same for every language."""

    id: str
    title: str
    difficulty: str
    minutes: int
    relpath: Path  # relative to solutions/ and exercises/
    lang: str = PYTHON

    @property
    def base_id(self) -> str:
        """The id without the language: what lessons, tests and links use."""
        return self.id.split("@", 1)[0]

    @property
    def python_relpath(self) -> Path:
        return self.relpath.with_suffix(".py")

    def in_lang(self, lang: str) -> Exercise | None:
        """This exercise in another language, or None if it has no solution in it."""
        if lang == self.lang:
            return self
        rel = self.relpath.with_suffix(LANGS[lang].ext)
        if lang != PYTHON and not (SOLUTIONS / rel).exists():
            return None
        return replace(self, id=self.base_id if lang == PYTHON else f"{self.base_id}@{lang}", relpath=rel, lang=lang)

    def languages(self) -> list[str]:
        return [k for k in LANGS if self.in_lang(k)]

    @property
    def track(self) -> str:
        return self.relpath.parts[0]

    @property
    def group(self) -> str:
        return self.relpath.parts[1] if len(self.relpath.parts) > 2 else ""

    @property
    def is_lesson(self) -> bool:
        return self.track == LEARN_TRACK

    @property
    def solution_path(self) -> Path:
        return SOLUTIONS / self.relpath

    @property
    def exercise_path(self) -> Path:
        return EXERCISES / self.relpath

    @property
    def test_path(self) -> Path:
        return TESTS / self.relpath.parent / f"test_{self.python_relpath.name}"

    def solution_source(self) -> str:
        return choose(read_source(self.solution_path), self.lang) if self.lang == PYTHON else read_source(self.solution_path)

    def python_source(self) -> str:
        return read_source(SOLUTIONS / self.python_relpath)

    def stub(self) -> str:
        return make_stub(self.solution_source(), str(self.solution_path), self.lang)

    def docstring(self) -> str:
        """The problem statement. For C++ and Rust it ends with what is different in that language."""
        doc = choose(ast.get_docstring(ast.parse(self.python_source())) or "", self.lang)
        if self.lang == PYTHON:
            return doc
        title = f"In {LANGS[self.lang].name}"
        note = self.language_note() or "The problem is the same; the examples are written as Python calls."
        return f"{doc.rstrip()}\n\n{title}\n{'-' * len(title)}\n{note}\n"

    def language_note(self) -> str:
        """The comment at the top of a C++ or Rust solution, without its first line ('// alg01 · Two Sum')."""
        lines = []
        for line in self.solution_source().splitlines():
            if not line.startswith("//"):
                break
            lines.append(line[2:].removeprefix(" ").rstrip())
        return "\n".join(x for x in lines[1:] if not x.startswith("gym: ")).strip("\n")

    def _strings(self, name: str) -> list[str]:
        """A module-level list of string literals such as HINTS, read without importing the file."""
        tree = ast.parse(self.python_source())
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
            if not any(isinstance(t, ast.Name) and t.id == name for t in targets) or node.value is None:
                continue
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                value = None
            if isinstance(value, (list, tuple)) and all(isinstance(h, str) for h in value):
                return list(value)
            raise ValueError(
                f"{self.id}: {name} must be a list of string literals (use implicit concatenation, not + or f-strings)"
            )
        return []

    def hints(self) -> list[str]:
        return [choose(h, self.lang) for h in self._strings("HINTS")]

    def steps(self) -> list[str]:
        """The steps of a build-it lab, one title each (STEPS in the solution file). Its tests are named
        test_step<N>_..., so that a run can be reported step by step."""
        return self._strings("STEPS")


def read_source(path: Path) -> str:
    """Decode a source file the way Python does (BOM, coding cookie, universal newlines)."""
    return importlib.util.decode_source(path.read_bytes())


def _parse(path: Path) -> tuple[Exercise | None, str | None]:
    rel = path.relative_to(SOLUTIONS)
    fm = FILE_RE.match(path.name)
    if fm is None:
        return None, f"{rel}: file name must look like <id>_<slug>.py, e.g. np01_pairwise_distances.py"
    try:
        doc = ast.get_docstring(ast.parse(read_source(path))) or ""
    except (SyntaxError, UnicodeDecodeError, ValueError) as exc:
        return None, f"{rel}: cannot parse: {exc}"
    first = doc.strip().splitlines()[0] if doc.strip() else ""
    hm = HEADER_RE.match(first)
    if hm is None:
        return None, (
            f"{rel}: first docstring line must be '<id> · <Title>  (<easy|medium|hard> · <N> min)', "
            f"got {first!r}"
        )
    if hm["id"] != fm["id"]:
        return None, f"{rel}: header id {hm['id']!r} does not match file id {fm['id']!r}"
    return Exercise(hm["id"], hm["title"], hm["difficulty"], int(hm["minutes"]), rel), None


@lru_cache(maxsize=1)
def load_catalog() -> tuple[tuple[Exercise, ...], tuple[str, ...]]:
    """Return (exercises in curriculum order, problems found while parsing)."""
    exercises: list[Exercise] = []
    problems: list[str] = []
    for path in sorted(SOLUTIONS.rglob("*.py")):
        if path.name == "__init__.py" or "__pycache__" in path.parts:
            continue
        ex, problem = _parse(path)
        if problem:
            problems.append(problem)
        if ex:
            exercises.append(ex)
    seen: dict[str, Exercise] = {}
    for ex in exercises:
        if ex.id in seen:
            problems.append(f"duplicate id {ex.id}: {seen[ex.id].relpath} and {ex.relpath}")
        seen[ex.id] = ex
    exercises.sort(key=lambda e: str(e.relpath))
    return tuple(exercises), tuple(problems)


def localise(ex: Exercise, lang: str) -> Exercise:
    """The exercise in this language if it exists there, otherwise in Python (NumPy, PyTorch, ...)."""
    return ex.in_lang(lang) or ex.in_lang(PYTHON)


def gym_catalog(lang: str = PYTHON) -> tuple[Exercise, ...]:
    """The practice exercises: everything except the exercises that belong to lessons."""
    return tuple(localise(e, lang) for e in load_catalog()[0] if not e.is_lesson)


def variants(lang: str) -> tuple[list[Exercise], list[str]]:
    """Every exercise that has a solution in a compiled language, and the solution files that fit no exercise."""
    exs = [v for e in load_catalog()[0] if (v := e.in_lang(lang))]
    known = {e.solution_path for e in exs}
    problems = [f"{p.relative_to(SOLUTIONS)}: no Python solution of the same name" for p in sorted(SOLUTIONS.rglob(f"*{LANGS[lang].ext}")) if p not in known]
    for ex in exs:
        first = ex.solution_source().split("\n", 1)[0]
        if first != f"// {ex.base_id} · {ex.title}":
            problems.append(f"{ex.relpath}: the first line must be '// {ex.base_id} · {ex.title}', got {first!r}")
    return exs, problems


def find(ex_id: str, lang: str | None = None) -> Exercise:
    """An exercise by id. 'alg01@rust' names the language; for a bare id, `lang` says which one is preferred."""
    base, _, named = ex_id.strip().lower().partition("@")
    for ex in load_catalog()[0]:
        if ex.id == base:
            if not named:
                return localise(ex, lang or PYTHON)
            if found := ex.in_lang(parse_lang(named)):
                return found
    raise KeyError(ex_id)


DIGITS = "0123456789"


@lru_cache(maxsize=1)
def _id_prefixes() -> frozenset[str]:
    return frozenset(e.id.rstrip(DIGITS) for e in load_catalog()[0])


def matches_track(ex: Exercise, query: str | None) -> bool:
    """Track filter. Exact id ('np02'), id prefix ('alg', 'wm', 'rl'), track number ('05'),
    folder name ('03_sliding_window', '02_numpy/'), or the start of a word ('numpy', 'trees', 'dynamic')."""
    if not query:
        return True
    q = query.lower().strip().rstrip("/").rsplit("/", 1)[-1]
    if q in (ex.id, ex.base_id):
        return True
    if q in _id_prefixes():
        return ex.base_id.rstrip(DIGITS) == q
    if q.isdigit():
        return ex.track.split("_", 1)[0] == q.zfill(2)
    if "_" in q:
        return ex.track.startswith(q) or ex.group.startswith(q)
    words = re.split(r"[^a-z0-9]+", f"{ex.track} {ex.group} {track_name(ex.track)}".lower())
    return any(w.startswith(q) for w in words if w)
