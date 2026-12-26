"""How values travel between the tests (Python) and a compiled answer.

A type is a small tuple, read from the learner's own signature by signatures.py:

    ("int", code, lo, hi)      code: struct letter of its place on the wire (i I q Q)
    ("bool",) ("float",) ("str",) ("char",) ("uchar",) ("void",)
    ("seq", T)                 a list                      ("set", T)       ("map", K, V)
    ("opt", T)                 T or None                   ("tuple", T, ...)
    ("node", kind)             a node: list, tree, shared (a list node in Rust that may form a cycle), graph
    ("object", name)           an object of one of the learner's classes
    ("func", (T, ...), R)      a function of the test that the answer may call

The other side of these encodings: harness.hpp (C++) and gym.rs (Rust).
"""

from __future__ import annotations

import array
import struct
from collections.abc import Callable
from functools import lru_cache

U32 = struct.Struct("=I")
I32 = struct.Struct("=i")
F64 = struct.Struct("=d")
_SIZES = {"i": 4, "I": 4, "q": 8, "Q": 8}
KEEP_FROM = 4096  # a list of numbers at least this long is sent once and then named (see worker.py)


class DoesNotFit(Exception):
    """A value of the test cannot be passed to the learner's types (a number too large for int, say)."""


def int_type(bits: int, signed: bool) -> tuple:
    lo, hi = (-(1 << bits - 1), (1 << bits - 1) - 1) if signed else (0, (1 << bits) - 1)
    code = {(32, True): "i", (32, False): "I", (64, False): "Q"}.get((bits, signed), "q")
    return ("int", code, lo, hi)


def show(t: tuple) -> str:
    """A type in words, for error messages."""
    if t[0] == "int":
        bits = (t[3] - t[2]).bit_length()
        return f"{'' if t[2] else 'unsigned '}{bits}-bit integer"
    return {"seq": "list", "opt": "optional value", "str": "string", "char": "character", "uchar": "character"}.get(t[0], t[0])


def _wrong(t: tuple, v) -> DoesNotFit:
    text = repr(v)
    return DoesNotFit(f"the test passes {text if len(text) < 80 else text[:77] + '...'}, which is not a {show(t)}: keep the types of the stub")


@lru_cache(maxsize=None)
def encoder(t: tuple) -> Callable:
    """encode(value, out: list of bytes, call) for a type; `call` numbers nodes, objects and functions."""
    kind = t[0]
    if kind == "int":
        pack, lo, hi = struct.Struct("=" + t[1]).pack, t[2], t[3]

        def enc(v, out, call):
            if not isinstance(v, int) or not lo <= v <= hi:
                raise _wrong(t, v)
            out.append(pack(v))
    elif kind == "bool":
        def enc(v, out, call):
            out.append(b"\1" if v else b"\0")
    elif kind == "float":
        def enc(v, out, call):
            out.append(F64.pack(v))
    elif kind == "str":
        def enc(v, out, call):
            if not isinstance(v, str):
                raise _wrong(t, v)
            b = v.encode()
            out.append(U32.pack(len(b)) + b)
    elif kind in ("char", "uchar"):
        def enc(v, out, call):
            if not isinstance(v, str) or len(v) != 1 or (kind == "char" and ord(v) > 127):
                raise _wrong(t, v)
            out.append(v.encode() if kind == "char" else U32.pack(ord(v)))
    elif kind in ("seq", "set"):
        inner, numbers = encoder(t[1]), t[1][0] == "int"

        def enc(v, out, call):
            if isinstance(v, (str, bytes, dict)) or not hasattr(v, "__len__"):
                raise _wrong(t, v)
            out.append(U32.pack(len(v)))
            if numbers:
                out.append(pack_numbers(t[1], v))
            else:
                for x in v:
                    inner(x, out, call)
    elif kind == "map":
        key, value = encoder(t[1]), encoder(t[2])

        def enc(v, out, call):
            out.append(U32.pack(len(v)))
            for k, x in v.items():
                key(k, out, call)
                value(x, out, call)
    elif kind == "opt":
        inner = encoder(t[1])

        def enc(v, out, call):
            out.append(b"\0" if v is None else b"\1")
            if v is not None:
                inner(v, out, call)
    elif kind == "tuple":
        parts = [encoder(x) for x in t[1:]]

        def enc(v, out, call):
            if len(v) != len(parts):
                raise _wrong(t, v)
            for part, x in zip(parts, v):
                part(x, out, call)
    elif kind == "node":
        def enc(v, out, call):
            out.append(I32.pack(call.nodes.number(v)))
    elif kind == "object":
        def enc(v, out, call):
            out.append(U32.pack(v._gym_id))
    elif kind == "func":
        def enc(v, out, call):
            out.append(I32.pack(call.register(v, t)))
    else:
        raise TypeError(f"cannot pass a {kind}")
    return enc


def pack_numbers(t: tuple, values) -> bytes:
    try:
        packed = array.array(t[1], values)
    except (OverflowError, TypeError):
        bad = next((v for v in values if not isinstance(v, int) or not t[2] <= v <= t[3]), values)
        raise _wrong(t, bad) from None
    if t[1] == "q" and t[2] != -(1 << 63) and values:  # a small type that travels as 64 bits
        bad = next((v for v in values if not t[2] <= v <= t[3]), None)
        if bad is not None:
            raise _wrong(t, bad)
    return packed.tobytes()


@lru_cache(maxsize=None)
def decoder(t: tuple) -> Callable:
    """decode(buffer, position, call) -> (value, new position)."""
    kind = t[0]
    if kind == "int":
        s = struct.Struct("=" + t[1])
        size, unpack = s.size, s.unpack_from
        return lambda b, p, call: (unpack(b, p)[0], p + size)
    if kind == "bool":
        return lambda b, p, call: (b[p] != 0, p + 1)
    if kind == "float":
        return lambda b, p, call: (F64.unpack_from(b, p)[0], p + 8)
    if kind == "char":
        return lambda b, p, call: (chr(b[p]), p + 1)
    if kind == "uchar":
        return lambda b, p, call: (chr(U32.unpack_from(b, p)[0]), p + 4)
    if kind == "str":
        def dec(b, p, call):
            end = p + 4 + U32.unpack_from(b, p)[0]
            return b[p + 4 : end].decode(errors="replace"), end
    elif kind in ("seq", "set"):
        inner, make = decoder(t[1]), set if kind == "set" else list
        if t[1][0] == "int":
            code, size = t[1][1], _SIZES[t[1][1]]

            def dec(b, p, call):
                end = p + 4 + U32.unpack_from(b, p)[0] * size
                a = array.array(code)
                a.frombytes(b[p + 4 : end])
                return make(a), end
        else:
            def dec(b, p, call):
                n, p = U32.unpack_from(b, p)[0], p + 4
                out = []
                for _ in range(n):
                    x, p = inner(b, p, call)
                    out.append(x)
                return (out if make is list else make(out)), p
    elif kind == "map":
        key, value = decoder(t[1]), decoder(t[2])

        def dec(b, p, call):
            n, p = U32.unpack_from(b, p)[0], p + 4
            out = {}
            for _ in range(n):
                k, p = key(b, p, call)
                out[k], p = value(b, p, call)
            return out, p
    elif kind == "opt":
        inner = decoder(t[1])

        def dec(b, p, call):
            return inner(b, p + 1, call) if b[p] else (None, p + 1)
    elif kind == "tuple":
        parts = [decoder(x) for x in t[1:]]

        def dec(b, p, call):
            out = []
            for part in parts:
                x, p = part(b, p, call)
                out.append(x)
            return tuple(out), p
    elif kind == "node":
        def dec(b, p, call):  # its row in the table of the answer, which follows the values
            return call.nodes.later(I32.unpack_from(b, p)[0]), p + 4
    elif kind == "void":
        return lambda b, p, call: (None, p)
    else:
        raise TypeError(f"cannot return a {kind}")
    return dec


def contains(t: tuple, kind: str) -> tuple | None:
    """The first type of this kind inside t."""
    if t[0] == kind:
        return t
    for x in t[1:]:
        for y in (x if isinstance(x, tuple) and x and isinstance(x[0], tuple) else (x,)):
            if isinstance(y, tuple) and y and (hit := contains(y, kind)):
                return hit
    return None


class Later:
    """A node of the answer, known by its row until the table has been read."""

    __slots__ = ("row",)

    def __init__(self, row: int) -> None:
        self.row = row


class Nodes:
    """The nodes of one call: numbered on the way out, matched to the same Python objects on the way back."""

    LINKS = {"list": ("next",), "shared": ("next",), "tree": ("left", "right"), "graph": ("neighbors",)}

    def __init__(self, kind: str, cls: type) -> None:
        self.kind, self.cls, self.links = kind, cls, self.LINKS[kind]
        self.all: list = []
        self.at: dict[int, int] = {}

    def number(self, node) -> int:
        k = self.at.get(id(node))
        if k is None:
            k = self.at[id(node)] = len(self.all)
            self.all.append(node)
        return k

    def later(self, row: int) -> Later:
        return Later(row)

    def table(self) -> bytes:
        """Every node that can be reached from the arguments (call after they are encoded)."""
        rows, i = [], 0
        while i < len(self.all):  # grows while it runs
            node = self.all[i]
            if not -(1 << 31) <= node.val < 1 << 31:
                raise DoesNotFit(f"the test uses a node with the value {node.val}, which does not fit in 32 bits")
            rows.append(I32.pack(node.val))
            if self.kind == "graph":
                rows.append(I32.pack(len(node.neighbors)))
                rows += [I32.pack(self.number(nb)) for nb in node.neighbors]
            else:
                rows += [I32.pack(-1 if (nb := getattr(node, link)) is None else self.number(nb)) for link in self.links]
            i += 1
        return I32.pack(len(self.all)) + b"".join(rows)

    def read_table(self, b: bytes, p: int) -> tuple[list, int]:
        n, p = I32.unpack_from(b, p)[0], p + 4
        rows = []
        for _ in range(n):
            origin, val = I32.unpack_from(b, p)[0], I32.unpack_from(b, p + 4)[0]
            p += 8
            k = len(self.links)
            if self.kind == "graph":
                k, p = I32.unpack_from(b, p)[0], p + 4
            rows.append((origin, val, struct.unpack_from(f"={k}i", b, p)))
            p += 4 * k
        nodes = [self.all[r[0]] if r[0] >= 0 else self.cls(r[1]) for r in rows]
        for node, (_, val, links) in zip(nodes, rows):
            node.val = val
            targets = [nodes[i] if i >= 0 else None for i in links]
            if self.kind == "graph":
                node.neighbors = targets
            else:
                for name, target in zip(self.links, targets):
                    setattr(node, name, target)
        return nodes, p


def resolve(v, nodes: list):
    """Replace every Later in a decoded value by its node."""
    if isinstance(v, Later):
        return nodes[v.row]
    if isinstance(v, (list, tuple, set)):
        return type(v)(resolve(x, nodes) for x in v)
    if isinstance(v, dict):
        return {k: resolve(x, nodes) for k, x in v.items()}
    return v


def write_back(old, new) -> None:
    """Give a changed container back to the test: the same objects, with the new contents."""
    if isinstance(old, dict):
        old.clear()
        old.update(new)
    elif isinstance(old, set):
        old.clear()
        old.update(new)
    elif isinstance(old, list):
        if old and len(old) == len(new) and all(isinstance(x, list) for x in old):
            for a, b in zip(old, new):
                write_back(a, b)
        else:
            old[:] = new
