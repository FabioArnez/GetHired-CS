"""Calls written in C++ or Rust, read as Python, for the "Try it" box.

The box calls the learner's function through the bridge, so what runs there is Python. `to_python` lets a learner write
the call the way the answer is written: `two_sum({2, 7, 11}, 9)`, `two_sum(&[2, 7, 11], 9)`, `let v = vec![1, 2];`. It
knows literals, names for values, and simple declarations; it does not know loops, lambdas or templates of one's own.
Python stays as it is, so the examples of a problem statement can be pasted.
"""

from __future__ import annotations

import re
from copy import deepcopy

NAMES = {
    "cpp": {
        "true": "True", "false": "False", "nullptr": "None", "nullopt": "None", "INT_MAX": "2147483647", "INT_MIN": "-2147483648",
        "LLONG_MAX": "9223372036854775807", "LLONG_MIN": "-9223372036854775808",
    },
    "rust": {"true": "True", "false": "False"},
}  # fmt: skip
TOKEN = re.compile(
    r"""(?P<space>\s+)
      | (?P<comment>//[^\n]*|/\*.*?\*/)
      | (?P<text>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')
      | (?P<number>\d[\d_']*(?:\.\d+)?(?:[eE][-+]?\d+)?(?P<suffix>[iu](?:8|16|32|64|128|size)|f(?:32|64)|[uUlL]{1,3}|f)?(?!\w))
      | (?P<name>[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*!?)
      | (?P<op>&&|\|\||->|==|!=|<=|>=|\.\.|.)""",
    re.X | re.S,
)
CONTAINERS = r"vector|array|deque|set|unordered_set|map|unordered_map|pair|tuple|optional|list|queue|stack"
# `vector<vector<int>> grid`, `const string& s`, `long long k`: a type in front of a name
CPP_TYPE = re.compile(
    rf"^(?P<pad>\s*)(?:const\s+)?(?:std::)?(?P<type>auto|bool|char|double|float|int|unsigned|size_t|string|long(?:\s+long)?|(?:{CONTAINERS})\s*<.*?>+|[A-Z]\w*)"
    r"(?:\s+const)?\s*[*&]*\s+[*&]*(?P<name>[A-Za-z_]\w*)\s*(?P<rest>=.*|\(.*\)|\{.*\}|)$",
    re.S,
)
SCALAR = re.compile(r"(?:bool|char|double|float|int|unsigned|size_t|long(?:\s+long)?)$")
RUST_LET = re.compile(r"^(?P<pad>\s*)let\s+(?:mut\s+)?(?P<name>[A-Za-z_]\w*)\s*(?::[^=]*)?=(?P<value>.*)$", re.S)
RUST_LIMIT = re.compile(r"^(?:std::)?([iu])(8|16|32|64|128)::(MAX|MIN)$")


class CannotRead(ValueError):
    pass


class Braces(list):
    """`{1, 2}` in C++: a list, a set or, when it holds pairs, a map. The type of the parameter decides (wire.py)."""

    def items(self):
        return [(k, v) for k, v in self]


HELPERS = {"_Braces": Braces}


def is_python(source: str) -> bool:
    try:
        compile(source, "<try>", "exec")
    except SyntaxError:
        return False
    return True


def to_python(source: str, lang: str) -> str:
    """The same call in Python. Raises CannotRead when that needs more than this small reader knows."""
    lines = [_statement(x, lang) for x in _statements(source)]
    out = "\n".join(x for x in lines if x.strip())
    if not is_python(out):
        if is_python(source):
            return source
        example = "two_sum({2, 7, 11}, 9)" if lang == "cpp" else "two_sum(&[2, 7, 11], 9)"
        raise CannotRead(
            f"This box reads calls and simple declarations, not whole programs. Write a call such as {example}, "
            "or the same call in Python, as in the examples of the problem."
        )
    return out


def _tokens(source: str) -> list[tuple[str, str]]:
    out, at, depth, before = [], 0, 0, ""
    while at < len(source):
        m = TOKEN.match(source, at)
        kind, text = "number" if m.lastgroup == "suffix" else m.lastgroup, m[0]
        if text.startswith("//") and (depth or before not in ("", ";", ")", "]", "}")):
            kind, text = "op", "//"  # 7 // 2 is a division in Python
        at += len(text)
        if kind == "comment":
            continue
        if kind == "op":
            depth += (text in "([{") - (text in ")]}")
        if kind != "space":
            before = text
        elif "\n" in text and not depth:
            before = ""
        if kind == "number":
            text = text.removesuffix(m["suffix"] or "").replace("'", "")
        out.append((kind, text))
    return out


def _statements(source: str) -> list[str]:
    """Cut at semicolons, and at line ends outside brackets."""
    parts, now, depth = [], "", 0
    for kind, text in _tokens(source):
        depth += (text in "([{") - (text in ")]}") if kind == "op" else 0
        if depth == 0 and (text == ";" or (kind == "space" and "\n" in text)):
            parts.append(now)
            now = text.rpartition("\n")[2] if kind == "space" else ""  # the indent of the next line
        elif kind == "space" and not now and parts:  # after a semicolon on the same line
            continue
        else:
            now += text
    return [*parts, now]


def _statement(text: str, lang: str) -> str:
    if lang == "rust" and (m := RUST_LET.match(text)):
        return f"{m['pad']}{m['name']} = {_expression(m['value'].strip(), lang)}"
    if lang == "cpp" and (m := CPP_TYPE.match(text)) and m["type"] not in ("return", "else"):
        rest, kind = m["rest"].strip(), m["type"]
        if rest.startswith("="):
            value = _expression(rest[1:].strip(), lang)
        elif rest and kind == "string":  # string s("abc");  string s{"abc"};  string s(3, 'a');
            value = f"_text({_expression(rest[1:-1], lang)})"
        elif rest and SCALAR.match(kind):  # int k(3);  int k{3};
            value = _expression(rest[1:-1], lang) or "0"
        elif rest.startswith("{"):
            value = _expression(rest, lang)
        elif kind[0].isupper():  # MinStack s;  LRUCache cache(2);
            value = kind + (_expression(rest, lang) or "()")
        elif rest:  # vector<int> v(3, 0);
            value = _expression(f"vector{rest}", lang)
        else:
            value = {"string": '""', "bool": "False"}.get(kind, "0" if "<" not in kind else "_Braces()")
        return f"{m['pad']}{m['name']} = {value}"
    return _expression(text, lang)


def _expression(text: str, lang: str) -> str:
    if lang == "cpp":  # vector<int>{1, 2}: the braces say enough
        text = re.sub(rf"(?:std::)?\b(?:{CONTAINERS})\s*<[^(){{}};]*>\s*(?=\{{)", "", text)
        text = re.sub(rf"(?:std::)?\b(?:{CONTAINERS})\s*<[^(){{}};]*>\s*(?=\()", "vector", text)
    else:
        text = re.sub(r"\.map\((?:String::from|\|\w+\|\s*\w+\.(?:to_string|to_owned|into)\(\))\)", "", text)
        text = re.sub(r"\.(?:to_string|to_owned|to_vec|into|clone|iter|as_str|as_slice|unwrap)\(\)", "", text)
        text = re.sub(r"\bas\s+(?:[iu](?:8|16|32|64|128|size)|f(?:32|64)|char)\b", "", text)
    tokens = _tokens(text)
    out: list[str] = []
    closers: list[str] = []  # what each open bracket ends with
    before = ""  # the last token that is not space
    skip = False
    for i, (kind, t) in enumerate(tokens):
        after = next((x for k, x in tokens[i + 1 :] if k != "space"), "")
        value_before = bool(before) and (before[-1] in ")]}\"'_" or before[-1].isalnum()) and before not in ("in", "and", "or", "not", "return")
        if kind == "space":
            if not skip:
                out.append(t)
            continue
        skip = False
        if kind == "name":
            t = _name(t, lang, after)
            skip = not t
        elif kind == "op":
            if t == "&" and not value_before or t == "*" and not value_before and after[:1].isalpha():
                skip, t = True, ""  # a reference, or what it points to
                if after == "mut":
                    tokens[tokens.index(("name", "mut"), i)] = ("space", "")
            elif t in "([":
                if t == "[" and (n := _repeat(tokens, i)):  # [0; 5]
                    t = "_times(["
                    closers.append(f"], {_expression(n, lang)})")
                else:
                    closers.append(")" if t == "(" else "]")
            elif t == "{" and lang == "cpp" and not _has_colon(tokens, i):
                t = "_Braces(["
                closers.append("])")
            elif t == "{":
                closers.append("}")
            elif t in ")]}":
                t = closers.pop() if closers else t
            elif t == ";":  # the count was read at the bracket: leave it out
                depth = 0
                for j in range(i + 1, len(tokens)):
                    depth += (tokens[j][1] in ("(", "[")) - (tokens[j][1] in (")", "]"))
                    if depth < 0:
                        break
                    tokens[j] = ("space", "")
                t = ""
            else:
                t = {"&&": " and ", "||": " or ", "->": ".", "!": "not "}.get(t, t)
        out.append(t)
        before = t or before
    return "".join(out).rstrip()


def _name(t: str, lang: str, after: str) -> str:
    t = t.removeprefix("std::").removeprefix("collections::")
    if t in NAMES[lang]:
        return NAMES[lang][t]
    if m := RUST_LIMIT.match(t):
        bits = int(m[2]) - (m[1] == "i")
        return str((1 << bits) - 1 if m[3] == "MAX" else -(1 << bits) if m[1] == "i" else 0)
    if after == "(" and lang == "cpp":
        t = {"string": "_text", "make_pair": "", "vector": "_filled"}.get(t, t)
    if lang == "rust":
        if t == "vec!":
            return ""
        if t in ("Some", "String::from", "Rc::new", "RefCell::new", "Box::new"):
            return ""
        t = {"HashMap::from": "dict", "BTreeMap::from": "dict", "HashSet::from": "set", "BTreeSet::from": "set", "VecDeque::from": "list"}.get(t, t)
        t = {"HashMap::new": "dict", "BTreeMap::new": "dict", "HashSet::new": "set", "BTreeSet::new": "set", "Vec::new": "list", "String::new": "str"}.get(t, t)
        t = t.removesuffix("::new")  # LruCache::new(2)
    return t


def _filled(n: int = 0, value=0) -> list:
    """vector<int>(3, 7): each element is a copy of its own, however deep it is."""
    return Braces(deepcopy(value) for _ in range(n))


def _times(cell: list, n: int) -> list:
    """vec![7; 3]"""
    return [deepcopy(cell[0]) for _ in range(n)]


def _text(*args) -> str:
    """string("abc"), string(3, 'a')"""
    return args[1] * args[0] if len(args) == 2 else str(*args)


HELPERS |= {"_filled": _filled, "_times": _times, "_text": _text}


def _inside(tokens: list, i: int) -> list[str]:
    """The tokens of the bracket that opens at i which are not in a bracket of their own."""
    out, depth = [], 0
    for kind, t in tokens[i:]:
        depth += (t in "([{") - (t in ")]}") if kind == "op" else 0
        if depth == 0:
            break
        if depth == 1:
            out.append(t)
    return out


def _has_colon(tokens: list, i: int) -> bool:
    """{"a": 1} is a dict of Python, also in the box of a C++ answer."""
    return ":" in _inside(tokens, i)


def _repeat(tokens: list, i: int) -> str:
    """The count of `[value; count]`, or ""."""
    depth, at = 0, None
    for j, (kind, t) in enumerate(tokens[i:], start=i):
        if kind != "op":
            continue
        depth += (t in "([{") - (t in ")]}")
        if t == ";" and depth == 1:
            at = j
        if depth == 0:
            return "".join(x for _, x in tokens[at + 1 : j]).strip() if at else ""
    return ""
