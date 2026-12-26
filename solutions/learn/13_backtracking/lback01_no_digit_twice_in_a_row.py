"""lback01 · Codes With No Digit Twice in a Row  (easy · 8 min)

Lesson: Backtracking: choose, explore, undo (learn/13_backtracking)
Kind: complete the missing lines. The loop is given.

Problem
-------
A code has `n` positions, and each position holds one of the digits 1, 2, ..., `m`. Return every code in which
no digit is followed by the same digit, each code as a list of `n` integers.

A digit may come back later in the code: [1, 2, 1] is allowed, [1, 1, 2] is not. The codes may be returned in
any order. For `n = 0` there is one code, the empty one.

Examples
--------
    codes(2, 3)  ->  [[1, 2], [1, 3], [2, 1], [2, 3], [3, 1], [3, 2]]
    codes(3, 2)  ->  [[1, 2, 1], [2, 1, 2]]
    codes(1, 3)  ->  [[1], [2], [3]]
    codes(2, 1)  ->  []          (the only digit would have to follow itself)
    codes(0, 3)  ->  [[]]

Constraints
-----------
0 <= n <= 12, 1 <= m <= 4.

Aim for
-------
One list `path` for the whole search, and no code that breaks the rule is ever built. There are
m * (m - 1)^(n - 1) codes for n >= 1, and the time is that number times n.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Record: the path is complete. What goes into `result`: the list `path`, or a picture of it as it is now?",
    "`result.append(path[:])`. With `result.append(path)` every recorded code is the same list object, and "
    "that list is empty when the search ends.",
    "The rule: the digit before position len(path) is `path[-1]`, if there is one. Skip `d` when it is equal: "
    "`if path and path[-1] == d: continue`. The test `path and` protects the first position.",
    "Choose, explore, undo are three lines, in this order: `path.append(d)`, `extend()`, `path.pop()`.",
]
# <<< HIDE


def codes(n: int, m: int) -> list[list[int]]:
    result: list[list[int]] = []
    path: list[int] = []  # ONE list for the whole search

    def extend() -> None:
        if len(path) == n:
            # Record: the path is complete.
            # >>> SOLUTION
            result.append(path[:])  # a copy: the search goes on changing `path`
            # <<< SOLUTION
            return
        for d in range(1, m + 1):  # which digit goes at position len(path)?
            # The rule: leave out `d` when the digit before it is the same.
            # >>> SOLUTION
            if path and path[-1] == d:
                continue
            # <<< SOLUTION
            # Choose, explore, undo.
            # >>> SOLUTION
            path.append(d)  # choose
            extend()  # explore
            path.pop()  # undo
            # <<< SOLUTION

    extend()
    return result


# >>> HIDE
# Notes
# -----
# Complexity: m choices for the first position and m - 1 for every later one, so m * (m - 1)^(n - 1) codes,
#   each copied in n steps. Besides the output the search needs the path and n + 1 frames: O(n) space.
# The twist was the rule between neighbours. It is tested before the choice is made, so a code that breaks it
#   is never built. The other way, building all m^n codes and throwing most of them away at the end, gives
#   the same list and does far more work: for n = 10 and m = 4 it builds 1 048 576 codes to keep 78 732.
# `path and path[-1] == d`: an empty list counts as false, and `and` stops there, so `path[-1]` is never read
#   on an empty path. Without the test, `path[-1]` raises IndexError at the first position.
# The copy: `result.append(path)` ties every entry of `result` to the one list that the search keeps changing.
#   When the search is over that list is empty, so the function would return a list of empty lists.
# This shape, a sequence in which every position has its own loop over the allowed items, is the one to use
#   whenever the order of the items in a result matters.
# <<< HIDE
