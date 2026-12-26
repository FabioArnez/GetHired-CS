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


def parse(text: str):
    # TODO: your code here
    raise NotImplementedError
