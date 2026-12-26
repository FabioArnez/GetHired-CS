"""alg15 · Longest Substring Without Repeating Characters  (medium · 20 min)

Pattern: variable-size sliding window + last-seen index map          Similar: LeetCode 3
Why it matters: the canonical variable-size window. Once you can say the window invariant out
loud ("s[left:right+1] never contains a repeated character") the rest of this folder is
variations. It is one of the most frequently used warm-ups in general coding loops.

Problem
-------
Given a string `s`, return the length of the longest substring (contiguous run of characters)
in which no character appears twice.

Examples
--------
    length_of_longest_substring("abcabcbb")  ->  3      "abc"
    length_of_longest_substring("bbbbb")     ->  1      "b"
    length_of_longest_substring("pwwkew")    ->  3      "wke" ("pwke" is not contiguous)
    length_of_longest_substring("")          ->  0

Constraints
-----------
0 <= len(s) <= 10^5. Any characters (letters, digits, spaces, symbols, non-ASCII).

Aim for
-------
O(n) time: each character enters the window once and leaves it at most once.
"""

from __future__ import annotations


def length_of_longest_substring(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError
