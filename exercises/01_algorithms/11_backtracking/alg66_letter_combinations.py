"""alg66 · Letter Combinations of a Phone Number  (medium · 20 min)

Pattern: backtracking over a Cartesian product                   Similar: LeetCode 17
Why it matters: the gentlest backtracking problem: the choices at each level are fixed and
there is nothing to prune, so you can focus on the template itself. It is also the shape
of exhaustive decoding: every position has a menu of options and you enumerate all paths.

Problem
-------
On an old phone keypad each digit 2-9 stands for a few letters (the `KEYPAD` dict below,
given). For a string `digits` made of the characters '2'..'9', return every string you can
get by replacing each digit with one of its letters, as a list of strings in any order.
If `digits` is empty, return an empty list (not [""]).

Examples
--------
    letter_combinations("46")  ->  ["gm", "gn", "go", "hm", "hn", "ho", "im", "in", "io"]  (any order)
    letter_combinations("7")   ->  ["p", "q", "r", "s"]
    letter_combinations("")    ->  []

Constraints
-----------
0 <= len(digits) <= 8, each character is one of '2'..'9'.

Aim for
-------
Recursive backtracking without itertools (the tests use itertools.product as the
reference). O(4^n * n) time: at most 4 letters per digit, n characters per string.
"""

from __future__ import annotations

KEYPAD = {
    "2": "abc",
    "3": "def",
    "4": "ghi",
    "5": "jkl",
    "6": "mno",
    "7": "pqrs",
    "8": "tuv",
    "9": "wxyz",
}


def letter_combinations(digits: str) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
