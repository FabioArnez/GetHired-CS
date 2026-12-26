"""What the tests call, and with which types.

`wanted` reads the names from the Python solution: every function and class with a SOLUTION block is the learner's,
everything else in that file (node classes, from_list, ...) is given and stays in Python. `find` reads the types from
the learner's C++ or Rust file, so `int` or `long long` is decided there and nowhere else.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field

from gymlib.bridge.wire import int_type


class SignatureError(Exception):
    """A function the tests call is missing from the file, or has a type the bridge does not know."""


# ----------------------------------------------------------------------------- the Python side


@dataclass
class Wanted:
    name: str  # as the tests call it
    params: list[str]
    defaults: dict  # name -> value, for parameters the tests may leave out
    optional: bool  # the Python version may return None
    kind: str = "function"  # function | method | property | init
    owner: str = ""


def _signature(fn: ast.FunctionDef, method: bool) -> tuple[list[str], dict]:
    args = fn.args.args[1 if method else 0 :]
    names = [a.arg for a in args]
    defaults = {}
    for name, node in zip(reversed(names), reversed(fn.args.defaults)):
        try:
            defaults[name] = ast.literal_eval(node)
        except ValueError:
            defaults[name] = None
    return names, defaults


def _may_be_none(fn: ast.FunctionDef) -> bool:
    text = ast.unparse(fn.returns) if fn.returns else "None"
    return "None" in text or text == "Any"


def wanted(source: str) -> list[Wanted]:
    marks = [i for i, line in enumerate(source.splitlines(), 1) if re.match(r"\s*# >>> SOLUTION\s*$", line)]

    def is_answer(node) -> bool:
        return any(node.lineno <= i <= node.end_lineno for i in marks)

    out: list[Wanted] = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_") and is_answer(node):
            out.append(Wanted(node.name, *_signature(node, False), _may_be_none(node)))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_") and is_answer(node):
            for fn in node.body:
                if not isinstance(fn, ast.FunctionDef) or (fn.name.startswith("_") and fn.name not in DUNDER):
                    continue
                kind = "init" if fn.name == "__init__" else "method"
                if any(isinstance(d, ast.Name) and d.id == "property" for d in fn.decorator_list):
                    kind = "property"
                out.append(Wanted(fn.name, *_signature(fn, True), _may_be_none(fn), kind, node.name))
            if not any(w.kind == "init" and w.owner == node.name for w in out):
                out.append(Wanted("__init__", [], {}, True, "init", node.name))
    # "# gym: property SparseVector.nz": an attribute that the tests read. It is a method nz() in C++ and Rust.
    for owner, name in re.findall(r"^# gym: property (\w+)\.(\w+)\s*$", source, re.M):
        out.append(Wanted(name, [], {}, True, "property", owner))
    return out


DUNDER = {"__init__": ("", "new"), "__len__": ("size", "len"), "__contains__": ("contains", "contains")}


def native_name(w: Wanted, lang: str) -> str:
    """What a method is called in the other language: __len__ is size() in C++ and len() in Rust."""
    if w.name in DUNDER:
        return DUNDER[w.name][lang == "rust"] or w.owner
    return w.name


# ----------------------------------------------------------------------------- the learner's side


@dataclass
class Param:
    text: str  # the type to declare a variable with, in the language itself
    type: tuple
    ref: str = ""  # Rust: "&" or "&mut"; C++: "&" for a reference that is not const
    back: bool = False  # the caller sees the changes made to it


@dataclass
class Native:
    wanted: Wanted
    name: str
    params: list[Param] = field(default_factory=list)
    returns: tuple = ("void",)
    receiver: str = ""  # Rust methods: "&self" or "&mut self"


def _blank(source: str, rust: bool) -> str:
    """The source with comments and the contents of strings replaced by spaces (same length, same lines)."""
    pattern = r'//[^\n]*|/\*.*?\*/|b?"(?:\\.|[^"\\])*"|' + (r"b?'(?:\\.[^']*|[^'\\])'" if rust else r"(?<![0-9a-fA-F])'(?:\\.|[^'\\])+'")
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m[0]), source, flags=re.S)


def split_top(text: str, sep: str = ",") -> list[str]:
    """Split at separators that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for i, ch in enumerate(text):
        if ch in "<([{":
            depth += 1
        elif ch in ")]}" or (ch == ">" and text[i - 1 : i] != "-"):
            depth -= 1
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    return [x.strip() for x in [*out, cur] if x.strip()]


def _closing(text: str, at: int) -> int:
    """The position of the bracket that closes the one at `at`."""
    pairs = {"(": ")", "{": "}"}
    opening, closing, depth = text[at], pairs[text[at]], 0
    for i in range(at, len(text)):
        depth += (text[i] == opening) - (text[i] == closing)
        if depth == 0:
            return i
    raise SignatureError("a bracket is never closed")


def _depths(text: str) -> list[int]:
    out, depth = [], 0
    for ch in text:
        depth -= ch == "}"
        out.append(depth)
        depth += ch == "{"
    return out


def _expander(pairs: list[tuple[str, str]]):
    """A function that writes out the learner's own names for types (`using Grid = vector<string>;`)."""
    names = dict(pairs)

    def expand(text: str) -> str:
        for _ in range(5):  # a name may be made of other names
            found = re.sub(r"(?<![\w:.])[A-Za-z_]\w*(?!\s*::)", lambda m: names.get(m[0], m[0]), text)
            if found == text:
                break
            text = found
        return text

    return expand if names else lambda text: text


_CPP_INTS = {
    "int": (32, True), "signed": (32, True), "unsigned": (32, False), "unsigned int": (32, False), "long": (64, True),
    "long int": (64, True), "long long": (64, True), "long long int": (64, True), "unsigned long": (64, False),
    "unsigned long long": (64, False), "size_t": (64, False), "ptrdiff_t": (64, True), "short": (16, True),
    "unsigned short": (16, False), "unsigned char": (8, False), "signed char": (8, True),
    **{f"{'u' if not s else ''}int{b}_t": (b, s) for b in (8, 16, 32, 64) for s in (True, False)},
}
_CPP_NODES = {"ListNode*": "list", "TreeNode*": "tree", "GraphNode*": "graph"}


def cpp_type(text: str, classes=()) -> tuple:
    t = re.sub(r"\b(?:const|std::|static|inline|constexpr|virtual|explicit|auto(?=\s*->))|&", " ", text.replace("std::", ""))
    t = re.sub(r"\s*([<>,*()])\s*", r"\1", re.sub(r"\s+", " ", t)).strip()
    if t in _CPP_INTS:
        return int_type(*_CPP_INTS[t])
    if t in _CPP_NODES:
        return ("opt", ("node", _CPP_NODES[t]))
    simple = {"bool": ("bool",), "double": ("float",), "float": ("float",), "string": ("str",), "char": ("char",), "void": ("void",)}
    if t in simple:
        return simple[t]
    if t.rstrip("*") in classes:
        return ("object", t.rstrip("*"))
    m = re.fullmatch(r"(\w+)<(.*)>", t)
    if m:
        outer, inside = m[1], m[2]
        if outer == "function":
            f = re.fullmatch(r"(.+?)\((.*)\)", inside)
            if f:
                return ("func", tuple(cpp_type(x, classes) for x in split_top(f[2])), cpp_type(f[1], classes))
        parts = [cpp_type(x, classes) for x in split_top(inside)]
        if outer in ("vector", "deque", "list") and len(parts) == 1:
            return ("seq", parts[0])
        if outer in ("set", "unordered_set") and len(parts) == 1:
            return ("set", parts[0])
        if outer in ("map", "unordered_map") and len(parts) == 2:
            return ("map", *parts)
        if outer == "optional" and len(parts) == 1:
            return ("opt", parts[0])
        if outer in ("pair", "tuple"):
            return ("tuple", *parts)
    raise SignatureError(f"the tests cannot use the type `{text.strip()}`: keep the types of the stub")


def _cpp_param(text: str, classes) -> Param:
    text = re.sub(r"=.*$", "", text, flags=re.S).strip()
    m = re.fullmatch(r"(.*?[\s&*>])(\w+)", text, re.S)
    declared = m[1].strip() if m and text not in _CPP_INTS else text
    t = cpp_type(declared, classes)
    by_ref = declared.endswith("&") and not re.match(r"\s*const\b", declared)
    return Param(re.sub(r"\bconst\b|&", "", declared).strip(), t, "&" if by_ref else "")


def _cpp_find(text: str, depths: list[int], name: str, level: int, span=(0, None)) -> tuple[str, str] | None:
    """(what stands before the name, the parameter list) of the definition of `name` at this depth of braces."""
    for m in re.finditer(rf"(?<![\w.>:~]){re.escape(name)}\s*\(", text[: span[1]]):
        if m.start() < span[0] or depths[m.start()] != level:
            continue
        open_at = m.end() - 1
        close_at = _closing(text, open_at)
        after = text[close_at + 1 :].lstrip()
        if not re.match(r"(?:const|noexcept|override|\s)*(?:->\s*[^{;]+)?[{:]", after):
            continue
        before = re.split(r"[;{}]|\b(?:public|private|protected)\s*:", text[: m.start()])[-1]
        before = re.sub(r"^\s*#.*$", "", before, flags=re.M)  # preprocessor lines
        trailing = re.match(r"(?:const|noexcept|\s)*->\s*([^{;]+)", after)
        return (trailing[1] if trailing else before).strip(), text[open_at + 1 : close_at]
    return None


def find_cpp(source: str, wants: list[Wanted]) -> list[Native]:
    text = _blank(source, rust=False)
    depths = _depths(text)
    classes = {w.owner for w in wants if w.owner}
    out = []
    in_place = re.search(r"^// gym: changes its arguments\s*$", source, re.M) is not None
    # "// gym: union is unite": the method that the tests call union has another name here, because union is a keyword.
    renamed = dict(re.findall(r"^// gym: (\w+) is (\w+)\s*$", source, re.M))
    aliases = re.findall(r"(?<!> )\busing\s+(\w+)\s*=\s*([^;]+);", text)
    aliases += [(name, t) for t, name in re.findall(r"\btypedef\s+([^;]+?)\s*\b(\w+)\s*;", text)]
    expand = _expander(aliases)
    for w in wants:
        name, span, level = renamed.get(w.name) or native_name(w, "cpp"), (0, None), 0
        if w.owner:
            m = re.search(rf"\b(?:class|struct)\s+{w.owner}\b[^;{{]*{{", text)
            if not m:
                raise SignatureError(f"the class {w.owner} is missing from your file")
            span, level = (m.end(), _closing(text, m.end() - 1)), 1
        hit = _cpp_find(text, depths, name, level, span)
        if hit is None:
            if w.kind == "init" and not w.params:
                out.append(Native(w, name))  # no constructor written: the default one
                continue
            raise SignatureError(f"{'the constructor' if w.kind == 'init' else 'the function'} {f'{w.owner}::' if w.owner else ''}{name} is missing from your file: keep the names of the stub")
        returns = ("void",) if w.kind == "init" else cpp_type(expand(hit[0]), classes)
        params = [_cpp_param(expand(p), classes) for p in split_top(hit[1])]
        for p in params:
            p.back = p.ref == "&" and (returns == ("void",) or in_place) and w.kind != "init"
            if returns == ("void",) and p.type[0] == "opt" and p.type[1][0] == "node" and w.kind != "init":
                p.back = True  # void reorder(ListNode* head): the nodes themselves are changed
        out.append(_checked(Native(w, name, params, returns)))
    return out


_RUST_INTS = {f"{'i' if s else 'u'}{b}": (b, s) for b in (8, 16, 32, 64) for s in (True, False)} | {"isize": (64, True), "usize": (64, False)}
_RUST_NODES = {"Box<ListNode>": "list", "Rc<RefCell<TreeNode>>": "tree", "Rc<RefCell<SharedNode>>": "shared", "Rc<RefCell<GraphNode>>": "graph"}


def rust_type(text: str, classes=()) -> tuple:
    t = re.sub(r"\s+", " ", text).strip()
    t = re.sub(r"^&(?:'\w+ )?(?:mut )?", "", t).strip()
    t = re.sub(r"\b(?:std|collections|rc|cell)::", "", t)
    if t in _RUST_INTS:
        return int_type(*_RUST_INTS[t])
    simple = {"bool": ("bool",), "f64": ("float",), "f32": ("float",), "String": ("str",), "str": ("str",), "char": ("uchar",), "()": ("void",), "": ("void",)}
    if t in simple:
        return simple[t]
    if t.replace(" ", "") in _RUST_NODES:
        return ("node", _RUST_NODES[t.replace(" ", "")])
    if t in classes:
        return ("object", t)
    if t.startswith("("):
        return ("tuple", *(rust_type(x, classes) for x in split_top(t[1:-1])))
    if t.startswith("["):
        return ("seq", rust_type(split_top(t[1:-1], ";")[0], classes))
    m = re.fullmatch(r"(?:Box<dyn |impl )(Fn|FnMut)\((.*?)\) ?-> ?(.+?)>?", t)
    if m:
        return ("func", tuple(rust_type(x, classes) for x in split_top(m[2])), rust_type(m[3], classes))
    m = re.fullmatch(r"(\w+) ?<(.*)>", t)
    if m:
        parts = [rust_type(x, classes) for x in split_top(m[2])]
        if m[1] in ("Vec", "VecDeque"):
            return ("seq", *parts)
        if m[1] in ("HashSet", "BTreeSet"):
            return ("set", *parts)
        if m[1] in ("HashMap", "BTreeMap"):
            return ("map", *parts)
        if m[1] == "Option":
            return ("opt", *parts)
    raise SignatureError(f"the tests cannot use the type `{text.strip()}`: keep the types of the stub")


def _rust_param(text: str, classes) -> Param:
    declared = text.split(":", 1)[1].strip()
    m = re.match(r"&(?:'\w+\s+)?(mut\b)?\s*", declared)
    ref = "" if not m else "&mut" if m[1] else "&"
    bare = declared[m.end() :].strip() if m else declared
    t = rust_type(bare, classes)
    if bare == "str":
        bare = "String"
    elif ref and bare.startswith("[") and len(split_top(bare[1:-1], ";")) == 1:  # a slice, not an array [T; n]
        bare = f"Vec<{bare[1:-1]}>"
    if bare.startswith("impl "):
        bare = f"Box<dyn {bare[5:]}>"
    return Param(bare, t, ref, back=ref == "&mut")


def find_rust(source: str, wants: list[Wanted]) -> list[Native]:
    text = _blank(source, rust=True)
    depths = _depths(text)
    classes = {w.owner for w in wants if w.owner}
    expand = _expander([(m[1], m[2]) for m in re.finditer(r"\btype\s+(\w+)\s*=\s*([^;]+);", text) if depths[m.start()] == 0])
    out = []
    for w in wants:
        name, spans, level = native_name(w, "rust"), [(0, len(text))], 0
        if w.owner:
            spans = [(m.end(), _closing(text, m.end() - 1)) for m in re.finditer(rf"\bimpl\s+{w.owner}\s*{{", text)]
            level = 1
            if not spans:
                raise SignatureError(f"`impl {w.owner}` is missing from your file")
        hit = None
        for a, b in spans:
            for m in re.finditer(rf"\bfn\s+{re.escape(name)}\s*\(", text[:b]):
                if m.start() >= a and depths[m.start()] == level:
                    hit = m
        label = f"{w.owner}::{name}" if w.owner else name
        if hit is None:
            raise SignatureError(f"the function {label} is missing from your file: keep the names of the stub")
        if not re.search(r"\bpub\s+$", text[: hit.start()]):
            raise SignatureError(f"the function {label} must be public: `pub fn {name}`")
        close_at = _closing(text, hit.end() - 1)
        params = split_top(text[hit.end() : close_at])
        after = re.match(r"\s*(?:->\s*([^{]+?))?\s*(?:where\b[^{]*)?{", text[close_at + 1 :])
        receiver = ""
        if params and re.fullmatch(r"&?\s*(?:mut\s+)?self", params[0]):
            receiver = params.pop(0)
        returns = ("void",) if w.kind == "init" else rust_type(expand((after[1] if after else None) or ""), classes)
        out.append(_checked(Native(w, name, [_rust_param(expand(p), classes) for p in params], returns, receiver)))
    return out


def body_of(source: str, name: str, lang: str) -> list[tuple[int, str]]:
    """(line number, code) for the lines of a function, without comments: for tests that forbid an operator."""
    text = _blank(source, rust=lang == "rust")
    for m in re.finditer(rf"\b{re.escape(name)}\s*\(", text):
        start = _closing(text, m.end() - 1)
        opening = re.match(r"[^;{}]*{", text[start + 1 :])
        if opening:
            at = start + opening.end()
            first = text.count("\n", 0, at) + 1
            return [(first + i, line) for i, line in enumerate(text[at + 1 : _closing(text, at)].split("\n"))]
    raise SignatureError(f"the function {name} is missing")


def _checked(n: Native) -> Native:
    if len(n.params) != len(n.wanted.params):
        raise SignatureError(f"{n.name} takes {len(n.params)} argument(s), but the tests pass {len(n.wanted.params)}: keep the signature of the stub")
    return n


def find(source: str, wants: list[Wanted], lang: str) -> list[Native]:
    return find_rust(source, wants) if lang == "rust" else find_cpp(source, wants)
