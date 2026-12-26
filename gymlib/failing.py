"""pytest plugin: which call made a test fail, and what came back (loaded by service.run_tests with `-p`).

A failing test is run once more with the learner's functions wrapped, so that nothing is slowed down or changed while a
test decides. The last call before the failure goes into the JUnit report as the property "gym_call":

    {"code": "two_sum([3, 3], 6)", "returned": "[0, 0]", "raised": "", "changed": "", "tryable": true, "tripped": ""}

`code` can be typed into the "Try it" box if `tryable`; for an object it holds the calls that led there. `tripped` is
the exception that the test itself ran into because it could not use what came back.
"""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
import types
from contextlib import contextmanager
from pathlib import Path

import pytest

from gymlib.bridge.signatures import Wanted, wanted
from gymlib.loader import ROOT, relpath_for_test

MAX_CHARS = 1500  # longer than this, a value is not written out
MAX_STEPS = 40  # calls on one object that can still be repeated by hand
MAX_FIRST_S = 1.5  # a slower test is not run a second time
HELPERS = {"ListNode": ("from_list", "to_list"), "TreeNode": ("from_level_list", "to_level_list"), "Node": ("build_graph", "to_adj_list")}


class NotLiteral(Exception):
    """The value cannot be written as code; the message is what to show in its place."""


class Writer:
    """Values as the code that makes them. One writer per call: it knows the nodes that were written already."""

    def __init__(self, module) -> None:
        self.module = module
        self.left = MAX_CHARS
        self.nodes: set[int] = set()

    def _spend(self, text: str) -> str:
        self.left -= len(text)
        if self.left < 0:
            raise NotLiteral("…")
        return text

    def write(self, v) -> str:
        if v is None or isinstance(v, (bool, int, str, bytes)) and type(v).__module__ == "builtins":
            if isinstance(v, int) and v.bit_length() > 4 * MAX_CHARS or isinstance(v, (str, bytes)) and len(v) > MAX_CHARS:
                raise NotLiteral("…")
            return self._spend(repr(v))
        if type(v) is float:
            return self._spend(repr(v) if math.isfinite(v) else f"float('{v}')")
        if type(v) is range:
            return self._spend(repr(v))
        if type(v) in (list, tuple, set, frozenset, dict):
            return self._container(v)
        name = type(v).__name__
        if name in HELPERS and hasattr(self.module, HELPERS[name][0]):
            return self._nodes(v, name)
        if name == "ndarray" and type(v).__module__ == "numpy":
            kind = "" if v.dtype.name in ("float64", "int64", "bool") else f", dtype=np.{v.dtype.name}"
            return self._array("np.array", v, kind, v.size)
        if name in ("Tensor", "Parameter") and type(v).__module__.startswith("torch"):
            kind = str(v.dtype)
            return self._array("torch.tensor", v.detach().cpu(), "" if kind in ("torch.float32", "torch.int64", "torch.bool") else f", dtype={kind}", v.numel())
        raise NotLiteral(f"<{name}>")

    def _container(self, v) -> str:
        if type(v) is dict:
            items = [f"{self.write(k)}: {self.write(x)}" for k, x in v.items()]
            return "{" + ", ".join(items) + "}"
        items = [self.write(x) for x in v]
        self._spend("  " * len(items))
        inside = ", ".join(items)
        if type(v) is list:
            return f"[{inside}]"
        if type(v) is tuple:
            return f"({inside},)" if len(items) == 1 else f"({inside})"
        name = "frozenset" if type(v) is frozenset else "set"
        return f"{name}()" if not items else f"frozenset({{{inside}}})" if name == "frozenset" else f"{{{inside}}}"

    def _array(self, make: str, v, kind: str, size: int) -> str:
        if size > 64:
            raise NotLiteral(f"<array of shape {tuple(v.shape)}>")
        return self._spend(f"{make}({v.tolist()!r}{kind})".replace("nan", "float('nan')").replace("inf", "float('inf')"))

    def _nodes(self, v, name: str) -> str:
        if id(v) in self.nodes:  # a node of a structure that is written already: a second copy would be another node
            raise NotLiteral(f"<the node with value {v.val}>")
        waiting, met = [v], set()
        while waiting:
            node = waiting.pop()
            if node is None or id(node) in met:
                continue
            met.add(id(node))
            if len(met) > MAX_CHARS:
                raise NotLiteral("…")
            waiting += [getattr(node, k, None) for k in ("next", "left", "right")] + list(getattr(node, "neighbors", ()))
        self.nodes |= met
        make, read = HELPERS[name]
        try:
            values = {"ListNode": _chain, "TreeNode": _levels}.get(name) or getattr(self.module, read)
            return f"{make}({self.write(values(v))})"
        except (AttributeError, ValueError):  # a list with a cycle, for example
            raise NotLiteral(f"<{name} with value {v.val}>") from None


def _chain(node) -> list:
    values, met = [], set()
    while node is not None:
        if id(node) in met:
            raise ValueError("a cycle")
        met.add(id(node))
        values.append(node.val)
        node = node.next
    return values


def _levels(root) -> list:
    """The tree in level order, with None for a missing child, as from_level_list reads it."""
    out, queue = [], [root]
    for node in queue:  # grows while it runs
        out.append(None if node is None else node.val)
        if len(out) > MAX_CHARS:
            raise ValueError("too large, or not a tree")
        if node is not None:
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


class Recorder:
    """Wraps the learner's functions and classes in a test's module `m`, and remembers the last call from outside."""

    def __init__(self, module, wanted_: list[Wanted]) -> None:
        self.module = module
        self.functions = {w.name: w for w in wanted_ if not w.owner and callable(getattr(module, w.name, None))}
        self.classes: dict[str, list[Wanted]] = {}
        if not hasattr(module, "torch"):  # the weights of a module are random: its calls cannot be repeated by hand
            for w in wanted_:
                if w.owner and isinstance(getattr(module, w.owner, None), type) and w.kind != "property":
                    self.classes.setdefault(w.owner, []).append(w)
        self.saved: list[tuple] = []
        self.steps: dict[int, list[str]] = {}  # id of an object -> the calls that led to its state
        self.partly: set[int] = set()  # objects with a call that cannot be written as code
        self.alive: list = []  # keeps those ids from being given to another object
        self.last: dict | None = None

    def __enter__(self):
        for name in self.functions:
            f = getattr(self.module, name)
            self._put(self.module, name, f, self._function(name, f))
        for owner, methods in self.classes.items():
            cls = getattr(self.module, owner)
            for w in methods:
                f = cls.__dict__.get(w.name)
                if isinstance(f, types.FunctionType):
                    self._put(cls, w.name, f, self._method(owner, w, f))
        return self

    def __exit__(self, *exc):
        for where, name, f, _ in self.saved:
            setattr(where, name, f)
        self.saved.clear()

    def _put(self, where, name: str, f, wrapped) -> None:
        self.saved.append((where, name, f, wrapped))
        setattr(where, name, wrapped)

    def _run(self, f, args, kwargs):
        """Call the original with the originals in place, so that a recursion is not recorded and not made deeper."""
        for where, name, original, _ in self.saved:
            setattr(where, name, original)
        try:
            return f(*args, **kwargs)
        finally:
            for where, name, _, wrapped in self.saved:
                setattr(where, name, wrapped)

    def _arguments(self, args, kwargs) -> tuple[str, bool]:
        writer, parts, whole = Writer(self.module), [], True
        for key, v in [("", x) for x in args] + [(f"{k}=", x) for k, x in kwargs.items()]:
            try:
                parts.append(key + writer.write(v))
            except NotLiteral as exc:
                parts.append(key + str(exc))
                whole = False
        return ", ".join(parts), whole

    def _outcome(self, run, args) -> tuple[object, BaseException | None]:
        try:
            result = run()
        except Exception as exc:
            text = str(exc).strip().splitlines()
            self.last["raised"] = f"{type(exc).__name__}: {text[0]}" if text else type(exc).__name__
            return None, exc
        try:
            text = Writer(self.module).write(result)
        except NotLiteral as exc:
            text = str(exc) if str(exc) != "…" else _size(result)
        for make, read in HELPERS.values():  # a node says little: show its values, and ask for them in the call too
            if text.startswith(make + "("):
                text = text[len(make) + 1 : -1]
                if self.last["one"] and hasattr(self.module, read):
                    self.last["code"] = f"{read}({self.last['code']})"
        self.last["returned"] = text
        return result, None

    def _function(self, name: str, f):
        def call(*args, **kwargs):
            __tracebackhide__ = True
            inside, whole = self._arguments(args, kwargs)
            self.last = {"code": f"{name}({inside})", "tryable": whole, "returned": "", "raised": "", "changed": "", "one": True}
            result, exc = self._outcome(lambda: self._run(f, args, kwargs), args)
            if exc is not None:
                raise exc
            if result is None and (after := self._arguments(args, kwargs)[0]) != inside:
                self.last["changed"] = after
            return result

        call.__name__ = name
        return call

    def _method(self, owner: str, w: Wanted, f):
        def call(this, *args, **kwargs):
            __tracebackhide__ = True
            inside, whole = self._arguments(args, kwargs)
            if w.kind == "init":
                self.steps[id(this)] = []
                self.alive.append(this)
            steps = self.steps.setdefault(id(this), [])
            line = {"init": f"x = {owner}({inside})", "__len__": "len(x)", "__contains__": f"{inside} in x"}.get(w.kind if w.kind == "init" else w.name, f"x.{w.name}({inside})")
            steps.append(line)
            if not whole:
                self.partly.add(id(this))
            few = len(steps) <= MAX_STEPS
            code = "\n".join(steps if few else [steps[0], f"# ... {len(steps) - 4} more calls ...", *steps[-3:]])
            self.last = {"code": code, "tryable": few and id(this) not in self.partly, "returned": "", "raised": "", "changed": "", "one": False}
            result, exc = self._outcome(lambda: self._run(f, (this, *args), kwargs), args)
            if exc is not None:
                raise exc
            return result

        call.__name__ = w.name
        return call


def _size(v) -> str:
    try:
        return f"<{type(v).__name__} of {len(v)} values>"
    except TypeError:
        return f"<{type(v).__name__}>"


def _tripped(excinfo, test_file: str) -> str:
    """The exception, if the test's own code raised it while it used the answer's result; "" for a failed assert."""
    if issubclass(excinfo.type, AssertionError) or excinfo.type.__module__ not in ("builtins", "numpy", "torch"):
        return ""
    where = str(excinfo.traceback[-1].path)
    if where != test_file and "solutions" not in Path(where).parts:
        return ""
    return f"{excinfo.type.__name__}: {str(excinfo.value).strip().splitlines()[0] if str(excinfo.value).strip() else ''}".rstrip(": ")


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    before = time.monotonic()  # for a compiled answer: without the cost of the bridge (bridge/plugin.py)
    outcome = yield
    if outcome.excinfo is None or outcome.excinfo[0].__name__ in ("TooSlow", "Skipped"):
        return
    if time.monotonic() - before > MAX_FIRST_S or "did not finish within" in str(outcome.excinfo[1]):  # worker.py: a call that hangs
        return
    module = getattr(item.module, "m", None)
    if not isinstance(module, types.ModuleType):
        return
    try:
        with _silence():  # what the learner prints was shown the first time
            call = _repeat(item, module, outcome.excinfo[0])
    except Exception:  # this is a service to the reader: a failure here must never hide the test's own
        return
    if call:
        call["tripped"] = _tripped(pytest.ExceptionInfo.from_exc_info(outcome.excinfo), str(item.path))
        item.user_properties.append(("gym_call", json.dumps(call)))


@contextmanager
def _silence():
    """Nothing reaches the output of pytest, neither from Python nor from a program that is started meanwhile."""
    kept = []
    for stream, fd in ((sys.stdout, 1), (sys.stderr, 2)):
        stream.flush()
        kept.append((stream, fd, os.dup(fd)))
    null = os.open(os.devnull, os.O_WRONLY)
    try:
        for _, fd, _ in kept:
            os.dup2(null, fd)
        yield
    finally:
        for stream, fd, copy in kept:
            stream.flush()
            os.dup2(copy, fd)
            os.close(copy)
        os.close(null)


def _repeat(item, module, failed: type) -> dict | None:
    answer = getattr(module, "_gym_answer", None)
    if answer is not None:
        answer.between_tests()
    random.seed(0)
    if "numpy" in sys.modules:
        sys.modules["numpy"].random.seed(0)
    if "torch" in sys.modules:
        sys.modules["torch"].manual_seed(0)
    source = (ROOT / "solutions" / relpath_for_test(item.path)).read_text()
    recorder = Recorder(module, wanted(source))
    try:
        with recorder:
            item.runtest()
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as exc:  # pytest's own "did not raise" is no Exception
        if type(exc) is not failed or recorder.last is None:
            return None
        recorder.last.pop("one")
        return recorder.last
    return None  # it passed this time: nothing certain can be said
