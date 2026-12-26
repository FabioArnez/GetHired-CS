"""lback02 · Every Way to Nest Brackets  (medium · 15 min)

Lesson: Backtracking: choose, explore, undo (learn/13_backtracking)
Kind: write it yourself.

Problem
-------
Return every string that is made of `n` opening brackets "(" and `n` closing brackets ")" and is correctly
nested. Each string appears once, and the order of the strings does not matter.

Correctly nested means: when the string is read from left to right, the number of ")" read so far is never
larger than the number of "(" read so far. For `n = 0` there is one such string, the empty one.

Examples
--------
    nestings(1)  ->  ["()"]
    nestings(2)  ->  ["(())", "()()"]
    nestings(3)  ->  ["((()))", "(()())", "(())()", "()(())", "()()()"]
    nestings(0)  ->  [""]

Constraints
-----------
0 <= n <= 9.

Aim for
-------
One path for the whole search, and no wrongly nested string is ever built: decide at every position which of
the two characters is still allowed there. Before you write, say how many levels the tree of choices has and
what a call must know to tell which choices are allowed.

Similar: LeetCode 22
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    'Each of the 2n positions holds "(" or ")". That is a sequence: every level of the tree fills one '
    "position, and a call has at most two choices.",
    'Which characters are allowed at a position depends on two numbers: how many "(" and how many ")" the '
    "path holds already. Pass both down as arguments of the recursive function.",
    'A "(" is allowed while the path holds fewer than n of them. A ")" is allowed while the path holds more '
    '"(" than ")".',
    "Two `if`s in the function, each with its own choose, explore, undo: `path.append(\"(\")`, "
    '`extend(opened + 1, closed)`, `path.pop()`, and the same with ")" and `closed + 1`. When the path has '
    '2n characters, record `"".join(path)`.',
]
# <<< HIDE


def nestings(n: int) -> list[str]:
    # >>> SOLUTION
    result: list[str] = []
    path: list[str] = []  # ONE list of characters for the whole search

    def extend(opened: int, closed: int) -> None:
        """`opened` and `closed`: how many "(" and how many ")" the path holds."""
        if len(path) == 2 * n:
            result.append("".join(path))  # join builds a new string: that is the copy
            return
        if opened < n:  # a "(" is allowed while one is left
            path.append("(")  # choose
            extend(opened + 1, closed)  # explore
            path.pop()  # undo
        if closed < opened:  # a ")" is allowed while a bracket is open
            path.append(")")  # choose
            extend(opened, closed + 1)  # explore
            path.pop()  # undo

    extend(0, 0)
    return result
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: the numbers of results are 1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862 for n = 0 to 9 (the Catalan
#   numbers, which grow by a factor of nearly 4 for each further pair). Each result has 2n characters, so the
#   time is the number of results times 2n. Besides the output: the path and 2n + 1 frames, O(n) space.
# The twist: the rule is not about the neighbour of a character but about two counts, and the two choices at
#   a position are not a loop over a list but two `if`s with different tests.
# Two kinds of state. `path` is shared by all calls, so every change to it is undone. `opened` and `closed`
#   are arguments: each call has its own, so there is nothing to undo for them.
# No dead ends: a path that obeys the two tests can always be completed, by closing what is open. So every
#   call leads to a result, and the search does no more work than its output needs.
# The other way: build all 2^(2n) strings of brackets and test each one with a counter or a stack. For n = 9
#   that builds 262 144 strings to keep 4 862.
# Related: alg19 checks whether one given string of brackets is valid. This exercise builds all valid ones.
# <<< HIDE
