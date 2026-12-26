"""ldp08 · The Longest Stretch That Occurs Twice  (medium · 15 min)

Lesson: Tables with rows and columns: grids and two strings (learn/14_dynamic_programming)
Kind: write it yourself.

Problem
-------
Return the length of the longest stretch of neighbouring characters that occurs at two different places in the
string `s`. The two occurrences start at different positions, and they may overlap. Return 0 if no character
occurs twice.

Examples
--------
    longest_repeat("banana")    ->  3     "ana" starts at position 1 and at position 3 (the two overlap)
    longest_repeat("abcabcx")   ->  3     "abc" starts at position 0 and at position 3
    longest_repeat("aaaa")      ->  3     "aaa" starts at position 0 and at position 1
    longest_repeat("abcd")      ->  0
    longest_repeat("")          ->  0

Constraints
-----------
0 <= len(s) <= 600.

Aim for
-------
O(n^2) time, with a table of (n + 1) by (n + 1) cells or two rows of it.
"""

from __future__ import annotations


def longest_repeat(s: str) -> int:
    # TODO: your code here
    raise NotImplementedError
