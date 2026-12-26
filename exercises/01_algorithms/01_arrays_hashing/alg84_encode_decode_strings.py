"""alg84 · Encode and Decode a List of Strings  (medium · 15 min)

Pattern: length-prefixed framing          Similar: LeetCode 271 (premium; NeetCode has a free version)
Why it matters: framing - turning a list of arbitrary payloads into one flat stream and back -
sits under wire protocols, file formats and sharded training data. The question is small,
but it tests whether you notice that a separator character can appear inside the data, and
whether you can argue that your format is unambiguous rather than hoping it is.

Problem
-------
Write two functions:
  * `encode(strs: list[str]) -> str` turns a list of strings into ONE string;
  * `decode(s: str) -> list[str]` turns that string back into the original list.

The only requirement is the round trip: decode(encode(strs)) == strs for EVERY list of
strings. That includes the empty list, lists of empty strings ([""] and ["", ""] are different
lists, and both differ from []), and strings containing absolutely any character: digits,
'#', ',', spaces, newlines, NUL characters, backslashes, quotes, accented letters, emoji -
and strings that look like whatever markers your own format uses ("3#abc", "#", "0#").

Rules:
  * `encode` must return a str and must not modify its input list.
  * The encoded string must carry all the information: no globals or caches that remember
    lists between calls (decode may be called much later, on a different machine).
  * Design the format yourself: do not use json, pickle, repr/eval or similar serialisers.

Examples
--------
    encode(["world", "model"])          ->  e.g. "5#world5#model"   (any format you like)
    decode(encode(["world", "model"]))  ->  ["world", "model"]
    decode(encode(["", "3#abc", "#"]))  ->  ["", "3#abc", "#"]
    decode(encode([]))                  ->  []
    decode(encode([""]))                ->  [""]

Constraints
-----------
0 <= len(strs) <= 10^5, total number of characters <= 10^6, any Unicode characters.

Aim for
-------
O(total characters) time for both functions: build the output with "".join, and in decode
move an index forward instead of repeatedly slicing off the front of the string.
"""

from __future__ import annotations


def encode(strs: list[str]) -> str:
    # TODO: your code here
    raise NotImplementedError


def decode(s: str) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
