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
  * Design the format yourself: do not use json, pickle, repr/eval or similar serializers.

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

# >>> HIDE
HINTS = [
    "Joining with a separator such as ',' fails as soon as a string contains ','. Escaping can be made "
    "to work but is fiddly. Is there a way to know where a string ends WITHOUT looking at its characters?",
    "Write each string's LENGTH in front of it, followed by a marker that cannot occur inside a number, "
    "e.g. '#': 'world' -> '5#world'. The decoder reads digits up to the first '#', then takes exactly that "
    "many characters, whatever they are.",
    "{{encode: ''.join(f'{len(s)}#{s}' for s in strs). decode: i = 0; while i < len(s): j = "
    "s.index('#', i); n = int(s[i:j]); out.append(s[j + 1 : j + 1 + n]); i = j + 1 + n. :: encode: "
    "for each s: out += to_string(s.size()) + '#' + s. decode: i = 0; while i < s.size(): j = "
    "s.find('#', i); n = stoi(s.substr(i, j - i)); push s.substr(j + 1, n); i = j + 1 + n. (substr "
    "takes a start and a LENGTH.) :: encode: for each s: push s.len(), '#' and s to a String. "
    "decode: rest = the text; while let Some((n, tail)) = rest.split_once('#'): parse n as usize, "
    "push tail[..n], rest = &tail[n..]. len() and slices both count bytes, so they agree.}}",
]
# <<< HIDE


def encode(strs: list[str]) -> str:
    # >>> SOLUTION
    # Each string becomes "<length>#<payload>". The length field holds only digits, so the
    # FIRST '#' after it always ends the field; the payload is then skipped by counting and is
    # never scanned, so it may contain '#', digits or anything else.
    return "".join(f"{len(s)}#{s}" for s in strs)  # one join: linear, not repeated +=
    # <<< SOLUTION


def decode(s: str) -> list[str]:
    # >>> SOLUTION
    out: list[str] = []
    i = 0  # start of the next length field
    while i < len(s):
        j = s.index("#", i)  # end of the length field (just a few digits away)
        start = j + 1
        end = start + int(s[i:j])
        out.append(s[start:end])  # take exactly `length` characters, whatever they are
        i = end  # jump over the payload; never slice off the front of s
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(N) time and space for both functions, N = total characters (the length fields
#   add O(len(strs) * log10(max length)) characters).
#
# Why a delimiter alone breaks: ",".join(strs) cannot tell ["a,b"] from ["a", "b"], and it also
#   collapses [] and [""] (both encode to ""). Picking an "unlikely" separator (a control
#   character, a weird Unicode symbol) only hides the bug: the problem says ANY character may
#   appear. Escaping does work (double every '#' inside a payload and end each string with '#,',
#   so '##' means a literal '#' and '#,' means "end of string"), but the decoder becomes a little
#   state machine and it is easy to get one case wrong.
#   Length prefixes sidestep the issue: the decoder never interprets payload characters.
# Why the '#' after the length: without it, "12" followed by "3abc..." is ambiguous (a length of
#   1, 12 or 123?). Alternatives: a fixed-width length field (e.g. always 8 digits, or 4 bytes
#   in a binary protocol), or a variable-length integer (protobuf varints).
# Common bugs:
#   * Searching for '#' from the start of the string, or splitting on '#': payloads may contain it.
#   * Slicing s = s[j + 1 + n:] in the loop: each slice copies the rest of the string, O(N^2).
#   * Forgetting the empty list / empty strings: [] -> "" and [""] -> "0#" must differ.
#   * Building the result with += in a loop (O(N^2) in general; CPython sometimes optimizes it,
#     but do not rely on it). Collect the pieces and join once.
#
# Real analogues (worth naming in the interview): HTTP's Content-Length header and chunked
#   transfer encoding (each chunk is "<hex length>\r\n<data>\r\n"); protobuf length-delimited
#   fields (varint length, then bytes); netstrings ("5:hello,"); Redis' RESP bulk strings
#   ("$5\r\nhello\r\n"); TFRecord files (a length plus a checksum before every record).
#
# Follow-ups interviewers ask:
#   * Items that are not strings (ints, nested lists)?  Add a type tag to each item, e.g.
#     "s5#world", "i3#-12", "l2#<item><item>" for a list of 2 encoded items. BitTorrent's bencode
#     is a real format in this style ("4:spam", "i3e", "l...e").
#   * Streaming decode (the input arrives in chunks)?  Keep a buffer and a small state machine:
#     read digits until '#', then wait until `length` characters are buffered, emit, repeat.
#     Length prefixes make this easy; with escaping you need to remember "was the last char an
#     escape?" across chunk boundaries.
#   * Bytes vs characters?  len() in Python counts code points. On the wire you would encode to
#     UTF-8 and prefix the BYTE length; 'e' with an accent is 2 bytes, most emoji are 4, and in
#     Java/JavaScript one emoji is 2 UTF-16 code units. Mixing units between the two ends is a
#     classic interoperability bug.
#   * Corrupted input?  Validate: the length field must be all digits, and start + length must
#     not exceed len(s); raise a clear error instead of returning garbage.
# Related: alg46 (serializing a tree: the same "make the format unambiguous" argument),
#   alg86 (why serialized subtrees need a delimiter before every value).
# <<< HIDE
