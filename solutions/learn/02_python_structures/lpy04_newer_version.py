"""lpy04 · Which Version Is Newer?  (easy · 15 min)

Lesson: Strings and tuples: values that cannot change (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
A version is a string of whole numbers separated by dots, such as "2.10.1". The numbers have no sign and may
be written with leading zeros: "1.05" means the numbers 1 and 5.

Two versions are compared number by number, from the left. The first place where the numbers differ decides
which version is newer. A number that is missing counts as 0, so "1.2" and "1.2.0" are the same version.

Return -1 if version `a` is older than version `b`, 1 if `a` is newer, and 0 if they are the same version.

Examples
--------
    compare_versions("1.2", "1.10")      ->  -1     (2 is less than 10, although "2" > "10" as text)
    compare_versions("2.0", "1.9.9")     ->  1      (the first numbers already differ)
    compare_versions("1.2", "1.2.0")     ->  0      (the missing third number counts as 0)
    compare_versions("1.05", "1.5")      ->  0      (05 and 5 are the same number)
    compare_versions("3", "3.0.1")       ->  -1
    compare_versions("7", "7")           ->  0

Constraints
-----------
A version has at least one number and at most 3 * 10^5 numbers. Every number has at most 9 digits.

Aim for
-------
O(n + m) time for versions of n and m characters. Decide first what you compare: pieces of text, or numbers.

Similar: LeetCode 165
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "`a.split('.')` gives the pieces of text between the dots. Text compares character by character, so "
    "'10' < '9'. Turn every piece into a number with `int(piece)`; that also removes leading zeros.",
    "Two sequences of numbers compare the way you need: element by element from the left, and the first "
    "difference decides. `[1, 2] < [1, 10]` is True.",
    "One case is left: `[1, 2]` and `[1, 2, 0]` must count as equal, but the shorter one compares as smaller. "
    "Make both the same length first by adding zeros at the end of the shorter one.",
    "`xs += [0] * (longest - len(xs))`, the same for `ys`, then return -1 if `xs < ys`, 1 if `xs > ys`, else 0.",
]
# <<< HIDE


def compare_versions(a: str, b: str) -> int:
    # >>> SOLUTION
    xs = [int(piece) for piece in a.split(".")]  # numbers, not text: as text, "10" < "9"
    ys = [int(piece) for piece in b.split(".")]
    longest = max(len(xs), len(ys))
    xs += [0] * (longest - len(xs))  # a missing number counts as 0
    ys += [0] * (longest - len(ys))
    if xs < ys:  # sequences compare element by element from the left; the first difference decides
        return -1
    if xs > ys:
        return 1
    return 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + m) time and space: one `split` and one `int` per piece, then one comparison pass.
# The twist is in two places.
#   1. Text against numbers. "1.10" > "1.2" as versions, but "1.10" < "1.2" as strings, because strings
#      compare character by character and "1" < "2". The pieces must become numbers before they are compared.
#   2. Lengths. Lists and tuples compare element by element, and when one runs out first the shorter one is
#      the smaller: [1, 2] < [1, 2, 0]. The problem says those are equal, so pad with zeros first (or remove
#      the zeros at the end of both with `pop()`, which is O(1) at the end of a list).
# Tuples would do as well: `tuple(xs) < tuple(ys)` follows the same rule. That rule is why sorting a list of
#   (major, minor) tuples puts versions in the right order.
# A slow way that passes the small tests: compare the two first numbers, then remove them with `pop(0)` or
#   cut them off the text with a slice, and repeat. Each removal at the front is O(n), so the total is O(n^2).
# `int("05")` is 5: `int` ignores leading zeros in text. (Written in code, 05 is a syntax error.)
# Follow-up: sort a list of version strings. `sorted(versions, key=...)` with a key function that returns
#   the tuple of numbers; py08 in the gym practices sort keys.
# <<< HIDE
