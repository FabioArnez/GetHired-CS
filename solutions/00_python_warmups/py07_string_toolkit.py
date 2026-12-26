"""py07 · String Toolkit  (easy · 10 min)

Skills: str.split / join, slicing [::-1], str.isalnum, Counter, itertools.groupby   Similar: LeetCode 151, 125, 387
Why it matters: string questions are common openers in coding rounds. The idiomatic version
of each is one or two lines; the non-idiomatic version (index loops, += in a loop) is slower,
longer and where the bugs hide.

Problem
-------
  * reverse_words(s: str) -> str
      Words are separated by runs of whitespace. Return the words in reverse order joined by
      single spaces, with no leading or trailing spaces.
  * is_palindrome(s: str) -> bool
      True if s reads the same backwards after lower-casing it and dropping every character
      that is not alphanumeric (str.isalnum). The empty string is a palindrome.
  * first_unique_index(s: str) -> int
      Index of the first character that occurs exactly once in s, or -1.
  * run_length_encode(s: str) -> str
      Replace every maximal run of one repeated character by that character followed by the
      run length, e.g. "aaabccdddd" -> "a3b1c2d4". s contains no digits.
      Build the result with ''.join(...), not with += in a loop.

Examples
--------
    reverse_words("  the sky   is blue ")    ->  "blue is sky the"
    is_palindrome("Never odd or even!")      ->  True
    is_palindrome("ab_a")                    ->  True     ('_' is dropped)
    is_palindrome("abc")                     ->  False
    first_unique_index("swiss")              ->  1        ('w')
    first_unique_index("aabb")               ->  -1
    run_length_encode("aaabccdddd")          ->  "a3b1c2d4"
    run_length_encode("")                    ->  ""

Constraints
-----------
0 <= len(s) <= 10^5, ASCII.

Aim for
-------
O(n) time for each function.
"""

from __future__ import annotations

import itertools
from collections import Counter

# >>> HIDE
HINTS = [
    "s.split() with no argument splits on any run of whitespace and drops empty strings.",
    "is_palindrome: build cleaned = ''.join(ch.lower() for ch in s if ch.isalnum()) and compare "
    "with cleaned[::-1] (or walk two pointers inward).",
    "first_unique_index: count first (Counter), then enumerate(s) to find the first count of 1. "
    "run_length_encode: itertools.groupby(s) yields (char, run) pairs.",
]
# <<< HIDE


def reverse_words(s: str) -> str:
    # >>> SOLUTION
    return " ".join(reversed(s.split()))  # split() with no argument ignores runs of whitespace
    # <<< SOLUTION


def is_palindrome(s: str) -> bool:
    # >>> SOLUTION
    cleaned = "".join(ch.lower() for ch in s if ch.isalnum())
    return cleaned == cleaned[::-1]
    # <<< SOLUTION


def first_unique_index(s: str) -> int:
    # >>> SOLUTION
    counts = Counter(s)  # pass 1: count
    for i, ch in enumerate(s):  # pass 2: first character seen exactly once
        if counts[ch] == 1:
            return i
    return -1
    # <<< SOLUTION


def run_length_encode(s: str) -> str:
    # >>> SOLUTION
    # groupby groups ADJACENT equal characters: exactly the runs we want.
    return "".join(f"{ch}{sum(1 for _ in run)}" for ch, run in itertools.groupby(s))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) each. is_palindrome uses O(n) extra memory for the cleaned copy; the
#   two-pointer version (skip non-alphanumerics from both ends) is O(1) extra; see alg09.
# ''.join vs +=: strings are immutable, so s += t may copy s every time: O(n^2) total in
#   the worst case. CPython often optimises += in place when nothing else references s, but
#   that is an implementation detail (not in PyPy, and it breaks as soon as another reference
#   exists). Collect pieces in a list and join once: always O(total length).
# split() vs split(" "): "a  b".split(" ") == ['a', '', 'b'] (empty strings between spaces);
#   split() with no argument handles any whitespace and drops empties.
# Useful string facts: s[::-1] reverses; str methods return NEW strings; ch.isalnum() is True
#   for Unicode letters too ('é'); s.casefold() is the robust lower() for comparisons;
#   ord('a') == 97 and chr(97) == 'a' (for 26-slot counting arrays, see alg03).
# groupby pitfall: it only merges ADJACENT equal keys; groupby("abca") gives four groups with
#   'a' twice. That is right for run-length encoding, wrong for global counts (use Counter).
# Follow-ups: decode "a3b1c2" (parse with re.findall(r"(\D)(\d+)", s) for multi-digit counts);
#   reverse words in place on a list of characters (reverse all, then reverse each word) in
#   O(1) extra space; first unique character in a stream (OrderedDict or queue + counts).
# <<< HIDE
