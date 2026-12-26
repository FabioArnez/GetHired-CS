"""Run C++ and Rust answers under the Python tests.

`load(relpath, lang)` returns a module that looks like the Python solution: the given parts (node classes, from_list,
...) are the Python ones, and every function and class the learner writes is a stand-in that forwards the call to a
compiled program (build.py, worker.py) and hands the result back (wire.py). The tests do not know the difference.
"""

from __future__ import annotations

import random
import struct
import types
import weakref
from pathlib import Path

from gymlib.bridge import build as builds
from gymlib.bridge.build import CompileError  # noqa: F401 - part of this module's interface
from gymlib.bridge import wire
from gymlib.bridge.codegen import is_numbers, node_kind
from gymlib.bridge.signatures import Native, body_of, wanted
from gymlib.bridge.wire import I32, U32
from gymlib.bridge.worker import REAL_CLOCK, LookupFailure, Worker, explain_crash
from gymlib.langs import LANGS
from gymlib.loader import ROOT, load_file, target_dir

I64 = struct.Struct("=q")
NODE_CLASS = {"list": "ListNode", "shared": "ListNode", "tree": "TreeNode", "graph": "Node"}


class Costs:
    """Seconds spent in the learner's code, and in the bridge around it, since the program started."""

    answer = 0.0
    bridge = 0.0


class Call:
    """What one call needs to remember: its nodes, and the functions the answer may call back."""

    def __init__(self, nodes: wire.Nodes | None) -> None:
        self.nodes = nodes
        self.functions: list = []


class Answer:
    """One compiled answer, ready to be called."""

    def __init__(self, source: Path, lang: str, python: types.ModuleType, python_source: str) -> None:
        self.source, self.lang, self.python = source, lang, python
        self.natives = builds.natives(source, lang, wanted(python_source))
        exe = builds.build(source, lang, self.natives)
        self.worker = Worker(exe, self._explain, self._shorten)
        self.functions: list = []  # functions of the test that live as long as an object (a random generator)
        self.live: weakref.WeakSet = weakref.WeakSet()

    def _explain(self, journal: list[bytes]) -> str | None:
        if self.lang != "cpp":
            return None
        return explain_crash(builds.build(self.source, self.lang, self.natives, checked=True), self.source, journal)

    def _shorten(self, text: str) -> str:
        """A panic arrives as 'message<sep>file:line'."""
        message, _, where = text.partition("\x1f")
        line = where.rpartition(":")[2]
        return f"{message} (line {line} of {self.source.name})" if self.source.name in where else message

    # ------------------------------------------------------------------ calling

    def call(self, i: int, args: tuple, kwargs: dict, owner=None):
        __tracebackhide__ = True
        start, spent = REAL_CLOCK(), Costs.answer
        try:
            return self._call(i, args, kwargs, owner)
        finally:
            Costs.bridge += REAL_CLOCK() - start - (Costs.answer - spent)

    def _arguments(self, n: Native, args: tuple, kwargs: dict) -> list:
        __tracebackhide__ = True
        names = n.wanted.params
        if len(args) > len(names) or any(k not in names for k in kwargs):
            raise TypeError(f"{n.wanted.name}() takes {len(names)} argument(s): {', '.join(names)}")
        given = dict(zip(names, args)) | kwargs
        missing = [k for k in names if k not in given and k not in n.wanted.defaults]
        if missing:
            raise TypeError(f"{n.wanted.name}() is missing: {', '.join(missing)}")
        return [given[k] if k in given else n.wanted.defaults[k] for k in names]

    def _call(self, i: int, args: tuple, kwargs: dict, owner):
        __tracebackhide__ = True
        n = self.natives[i]
        values = self._arguments(n, args, kwargs)
        kind = node_kind(n)
        call = Call(wire.Nodes(kind, getattr(self.python, NODE_CLASS[kind])) if kind else None)
        call.register = lambda f, t: self._register(f, t)
        self.worker.ensure()
        body: list[bytes] = []
        if owner is not None:
            if owner._gym_generation != self.worker.generation:
                raise RuntimeError("this object was lost when your program crashed or was stopped earlier in the test")
            body.append(U32.pack(owner._gym_id))
        for p, v in zip(n.params, values):
            if is_numbers(p):
                self._numbers(p.type, v, body, call)
            else:
                wire.encoder(p.type)(v, body, call)
        head = struct.pack("=H", i) + (call.nodes.table() if kind else b"")
        answer = self.worker.ask(head + b"".join(body), self._callback)
        Costs.answer += I64.unpack(answer[-8:])[0] / 1e9
        if n.wanted.kind == "init":
            return U32.unpack_from(answer)[0]
        result, p = wire.decoder(n.returns)(answer, 0, call)
        changed = []
        for param, v in zip(n.params, values):
            if param.back and param.type[0] != "object":
                new, p = wire.decoder(param.type)(answer, p, call)
                changed.append((v, new))
        if kind:
            nodes, p = call.nodes.read_table(answer, p)
            result = wire.resolve(result, nodes)
            changed = [(v, wire.resolve(new, nodes)) for v, new in changed]
        for v, new in changed:
            wire.write_back(v, new)
        if result is None and n.returns[0] == "opt" and not n.wanted.optional:
            raise LookupFailure(f"{n.name} returned {'None' if self.lang == 'rust' else 'nullopt'}")
        return result

    def _numbers(self, t: tuple, v, body: list, call: Call) -> None:
        """A long list that comes again and again (searching the same 500 000 numbers) is sent once."""
        w = self.worker
        if not isinstance(v, list) or len(v) < wire.KEEP_FROM:
            body.append(b"\0")
            wire.encoder(t)(v, body, call)
        elif w.kept is not None and w.kept[0] == t and w.kept[1] == v:
            body.append(b"\2" + U32.pack(w.kept_id))
        else:
            data: list[bytes] = []
            wire.encoder(t)(v, data, call)
            w.kept_id += 1
            w.kept = (t, list(v))
            body += [b"\1" + U32.pack(w.kept_id), *data]

    def _register(self, f, t: tuple) -> int:
        if f is None:
            f = random.Random()
        if not callable(f):
            f = f.random  # a random number generator: the answer receives its random()
        self.functions.append((f, t))
        return len(self.functions) - 1

    def _callback(self, body: bytes) -> bytes:
        __tracebackhide__ = True
        f, t = self.functions[I32.unpack_from(body)[0]]
        p, args = 4, []
        for a in t[1]:
            x, p = wire.decoder(a)(body, p, None)
            args.append(x)
        out: list[bytes] = []
        wire.encoder(t[2])(f(*args), out, None)
        return b"".join(out)

    def body_of(self, name: str) -> list[tuple[int, str]]:
        """The lines of one of the learner's functions, without comments."""
        return body_of(self.source.read_text(), name, self.lang)

    def between_tests(self) -> None:
        """A new process for the next test, unless an object of this one is still in use."""
        if not len(self.live):
            self.worker.fresh()
            self.functions.clear()

    # ------------------------------------------------------------------ the module the tests see

    def module(self) -> types.ModuleType:
        out = types.ModuleType(self.python.__name__ + f"_{self.lang}")
        out.__dict__.update({k: v for k, v in vars(self.python).items() if not k.startswith("__")})
        out.__doc__ = self.python.__doc__
        out._gym_answer = self
        methods: dict[str, dict] = {}
        for i, n in enumerate(self.natives):
            if n.wanted.owner:
                methods.setdefault(n.wanted.owner, {})[n.wanted.name] = self._method(i, n)
            else:
                setattr(out, n.name, self._function(i, n))
        for name, body in methods.items():
            setattr(out, name, type(name, (), body))
        # The given functions stay in Python. They get their names from `out`, so they call this answer, not the reference.
        theirs = {n.wanted.owner or n.wanted.name for n in self.natives}
        for name, f in vars(self.python).items():
            if isinstance(f, types.FunctionType) and f.__module__ == self.python.__name__ and name not in theirs:
                copy = types.FunctionType(f.__code__, out.__dict__, f.__name__, f.__defaults__, f.__closure__)
                copy.__kwdefaults__, copy.__doc__ = f.__kwdefaults__, f.__doc__
                setattr(out, name, copy)
        return out

    def _function(self, i: int, n: Native):
        def f(*args, **kwargs):
            __tracebackhide__ = True
            return self.call(i, args, kwargs)

        f.__name__ = f.__qualname__ = n.name
        return f

    def _method(self, i: int, n: Native):
        if n.wanted.kind == "init":
            def f(this, *args, **kwargs):
                __tracebackhide__ = True
                this._gym_id = self.call(i, args, kwargs)
                this._gym_generation = self.worker.generation
                self.live.add(this)
        else:
            def f(this, *args, **kwargs):
                __tracebackhide__ = True
                return self.call(i, args, kwargs, owner=this)
        f.__name__ = f.__qualname__ = n.wanted.name
        return property(f) if n.wanted.kind == "property" else f


def python_file(relpath: Path) -> Path:
    """The Python solution, which holds the given parts and the names the tests call."""
    return (ROOT / "solutions" / relpath).with_suffix(".py")


def load(relpath: str | Path, lang: str, folder: Path | None = None) -> types.ModuleType:
    """The answer `<folder>/<relpath>` in a compiled language, as a module. `relpath` is that of the Python file."""
    relpath = Path(relpath).with_suffix(LANGS[lang].ext)
    source = (folder or target_dir()) / relpath
    if not source.exists():
        raise FileNotFoundError(f"{source} does not exist")
    python = python_file(relpath)
    return Answer(source, lang, load_file(python), python.read_text()).module()


def prepare(source: Path, relpath: Path, lang: str) -> None:
    """Compile an answer without running it, so that errors are reported before the tests start."""
    builds.build(source, lang, builds.natives(source, lang, wanted(python_file(relpath).read_text())))
