"""pe11 · A Small JSON Parser  (medium · 40 min)

Pattern: recursive descent, scannerless parsing, error reporting        Similar: LeetCode 224 / 385 (parsers)
Why it matters: "write a parser for a small language" is a classic live-coding question in
practical-engineering rounds (reported in Google DeepMind research-engineer loops and in
CodeSignal-style progressive assessments). JSON is the friendliest grammar: small, recursive,
with plenty of edge cases. It checks that you can structure a cursor-based parser and reject bad input cleanly.

Problem
-------
Implement `parse(text: str)` that turns a JSON document into Python values, WITHOUT the `json` module
(the tests use `json.loads` as the oracle). Mapping: object -> dict, array -> list, string -> str,
number -> int or float, true/false -> True/False, null -> None.

Build it in levels (the tests are grouped the same way, so you can pass them one at a time):

Level 1 - scalars and whitespace
    `null`, `true`, `false`, and numbers. An integer (no fraction, no exponent) becomes `int`;
    anything with `.` or `e`/`E` becomes `float`. Number grammar:
        -? (0 | [1-9][0-9]*) (. [0-9]+)? ([eE] [+-]? [0-9]+)?
    so `01`, `+1`, `.5`, `1.`, `1e` and `--1` are all invalid. `-0` is the int 0, `-0.0` is a float.
    Whitespace (space, \\t, \\n, \\r) is allowed around any token and is ignored.

Level 2 - strings
    Delimited by double quotes. Escapes: \\" \\\\ \\/ \\b \\f \\n \\r \\t and \\uXXXX (4 hex digits, either case).
    A high surrogate escape followed by a low one (e.g. "\\ud83d\\ude00") combines into ONE character.
    A lone surrogate escape is kept as that single surrogate code point (as `json.loads` does).
    Raw control characters (code point < 0x20, e.g. a real newline) inside a string are invalid,
    as is any other escape (`\\x`, `\\a`) or a truncated one (`\\u12`).

Level 3 - arrays and objects
    `[1, 2, 3]`, `{"a": 1}`, nested arbitrarily. Object keys are strings. On duplicate keys the
    last one wins. No trailing commas, no missing commas or colons, no unquoted keys.

Level 4 - errors
    Malformed input raises `ValueError`. The message must contain the 0-based character position
    where the problem was detected, e.g. "expected ',' or ']' at position 7". Empty or
    whitespace-only text is invalid; so is anything after the first complete value
    (`"1 2"`, `"{} x"`) - for that case report the position of the first extra character.
    `NaN`, `Infinity` and comments are not JSON. Never let `IndexError` or `RecursionError` on
    ordinary malformed input escape.

Examples
--------
    parse('{"a": [1, 2.5, true, null]}')  ->  {"a": [1, 2.5, True, None]}
    parse('  "x\\\\ny"  ')                   ->  "x\\ny"          (a real newline)
    parse('"\\\\ud83d\\\\ude00"')               ->  "\\U0001F600"
    parse('-12e-1')                         ->  -1.2
    parse('[1,]')                           ->  ValueError
    parse('01')                             ->  ValueError
    parse('1 2')                            ->  ValueError  (position 2)

Constraints
-----------
Input up to ~10^5 characters; nesting depth up to ~100 must work. Standard library only, and do not
import `json`.

Aim for
-------
One left-to-right pass, O(n) time (watch out for repeated string concatenation or slicing
the remaining text on every step). Structure: one small function per grammar rule
(`value`, `object`, `array`, `string`, `number`) sharing a cursor.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Grammar first: value := object | array | string | number | true | false | null. Each rule becomes one "
    "function that looks at the current character and decides which rule to call. Keep an index `i` into the text.",
    "Write `value()` to skip whitespace, then dispatch on text[i]: '{', '[', '\"', '-' or a digit, else a literal. "
    "Everything returns the parsed value and advances the shared index (a small class with self.i, or a closure with nonlocal).",
    "Numbers: match the grammar step by step (optional '-', then '0' OR a nonzero digit followed by digits, then optional "
    "fraction, then optional exponent), remember the start index, and convert the slice with int()/float() at the end. "
    "Strings: loop until the closing quote, collecting chunks in a list and ''.join at the end.",
    "Surrogates: after decoding \\uXXXX, if it is in 0xD800..0xDBFF and the next six characters are \\uYYYY with YYYY in "
    "0xDC00..0xDFFF, combine with 0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00). "
    "After the top-level value, skip whitespace and require i == len(text).",
]
# <<< HIDE

# >>> HIDE
_WS = " \t\n\r"
_SIMPLE_ESC = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
_HEX = "0123456789abcdefABCDEF"
# <<< HIDE


def parse(text: str):
    # >>> SOLUTION
    n = len(text)
    i = 0  # the cursor, shared by all the helper functions below (scannerless design)

    def fail(msg: str):
        raise ValueError(f"{msg} at position {i}")

    def skip_ws() -> None:
        nonlocal i
        while i < n and text[i] in _WS:
            i += 1

    def literal(word: str, val):
        nonlocal i
        if text.startswith(word, i):
            i += len(word)
            return val
        fail(f"invalid literal, expected {word!r}")

    def digits() -> None:
        nonlocal i
        start = i
        while i < n and "0" <= text[i] <= "9":
            i += 1
        if i == start:
            fail("expected a digit")

    def number():
        nonlocal i
        start = i
        is_float = False
        if text[i] == "-":
            i += 1
        if i < n and text[i] == "0":
            i += 1  # a leading zero must stand alone: "01" leaves the "1" as trailing garbage
        else:
            if i >= n or not ("1" <= text[i] <= "9"):
                fail("expected a digit")
            digits()
        if i < n and text[i] == ".":
            is_float = True
            i += 1
            digits()
        if i < n and text[i] in "eE":
            is_float = True
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            digits()
        s = text[start:i]
        return float(s) if is_float else int(s)

    def hex4() -> int:
        nonlocal i
        h = text[i : i + 4]
        if len(h) < 4 or any(c not in _HEX for c in h):
            fail("invalid \\u escape")
        i += 4
        return int(h, 16)

    def string() -> str:
        nonlocal i
        i += 1  # opening quote
        parts: list[str] = []
        while True:
            if i >= n:
                fail("unterminated string")
            c = text[i]
            if c == '"':
                i += 1
                return "".join(parts)
            if c < " ":
                fail("control character in string")
            if c != "\\":
                parts.append(c)
                i += 1
                continue
            i += 1  # the backslash
            if i >= n:
                fail("unterminated string")
            e = text[i]
            if e in _SIMPLE_ESC:
                parts.append(_SIMPLE_ESC[e])
                i += 1
            elif e == "u":
                i += 1
                cp = hex4()
                # a high surrogate followed by \uDC00..\uDFFF is one astral character
                if 0xD800 <= cp <= 0xDBFF and text.startswith("\\u", i):
                    save = i
                    i += 2
                    lo = hex4()
                    if 0xDC00 <= lo <= 0xDFFF:
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    else:
                        i = save  # not a pair: leave the second escape to be decoded on its own
                parts.append(chr(cp))
            else:
                fail("invalid escape")

    def array() -> list:
        nonlocal i
        i += 1
        out: list = []
        skip_ws()
        if i < n and text[i] == "]":
            i += 1
            return out
        while True:
            out.append(value())
            skip_ws()
            if i < n and text[i] == ",":
                i += 1
            elif i < n and text[i] == "]":
                i += 1
                return out
            else:
                fail("expected ',' or ']'")

    def obj() -> dict:
        nonlocal i
        i += 1
        out: dict = {}
        skip_ws()
        if i < n and text[i] == "}":
            i += 1
            return out
        while True:
            skip_ws()
            if i >= n or text[i] != '"':
                fail("expected a string key")
            key = string()
            skip_ws()
            if i >= n or text[i] != ":":
                fail("expected ':'")
            i += 1
            out[key] = value()  # duplicate keys: the last one wins
            skip_ws()
            if i < n and text[i] == ",":
                i += 1
            elif i < n and text[i] == "}":
                i += 1
                return out
            else:
                fail("expected ',' or '}'")

    def value():
        skip_ws()
        if i >= n:
            fail("unexpected end of input")
        c = text[i]
        if c == "{":
            return obj()
        if c == "[":
            return array()
        if c == '"':
            return string()
        if c == "-" or "0" <= c <= "9":
            return number()
        if c == "t":
            return literal("true", True)
        if c == "f":
            return literal("false", False)
        if c == "n":
            return literal("null", None)
        fail("unexpected character")

    result = value()
    skip_ws()
    if i != n:
        fail("extra data after JSON value")
    return result
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time; O(depth) stack plus the output.
# Scannerless vs tokenizer: here each rule reads characters directly (scannerless). The classic alternative is
#   a lexer producing tokens ('{', ',', STRING, NUMBER, ...) and a parser consuming them. Tokenising is cleaner
#   for big grammars and gives good error positions per token; for JSON, whose tokens are unambiguous from the
#   first character, scannerless is shorter. Say which you chose and why.
# Grammar to code: one function per rule, decide with ONE character of lookahead (LL(1)). JSON needs no backtracking;
#   the only "peek two" is the \uXXXX surrogate pair.
# Common bugs: accepting "01" or "1." (follow the number grammar exactly); trailing commas ("[1,]" - after a comma a
#   value is REQUIRED); forgetting trailing garbage; `s += ch` in a loop (quadratic in bad cases; use a list);
#   IndexError at end of input (always test i < n before text[i]); allowing raw newlines in strings; float("nan") slipping
#   in by using float() on an unvalidated token; treating "-0" as float.
# Recursion depth: each nesting level costs a few Python frames, so ~1000 nested '[' hits RecursionError (json.loads
#   does too, from its C scanner or Python fallback). Follow-ups: (a) turn RecursionError into ValueError("too deeply
#   nested"), or cap depth explicitly (e.g. 512), which also defuses adversarial input; (b) make it iterative with an
#   explicit stack of containers - a state machine that pushes on '[' / '{' and pops on the closer.
# Other follow-ups: streaming / incremental parse of huge files (generator of events, like SAX vs DOM); pretty
#   error messages with line and column (count '\n' before the position); parse_float/parse_int hooks; big ints
#   (Python ints are unbounded, JSON in JavaScript is not); serialisation (`dumps`) with proper escaping and
#   round-trip property tests (parse(dumps(x)) == x), which is exactly how the tests here check you.
# Related: pe01 (class design with edge cases), alg for stack-based parsing (balanced brackets).
# <<< HIDE
