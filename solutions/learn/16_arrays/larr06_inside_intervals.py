"""larr06 · Which Interval Holds Which Number  (easy · 15 min)

Lesson: Shapes that stretch: broadcasting (learn/16_arrays)
Kind: write it yourself.

Problem
-------
`numbers` has shape (n,). `intervals` has shape (m, 2): each row is one interval [start, end). The start belongs to the
interval and the end does not, as in a slice.

Return two arrays:

  * `inside`, shape (n, m), of booleans: `inside[i, j]` is True if interval j contains number i;
  * `count`, shape (n,), of integers: how many of the intervals contain number i.

Examples
--------
    numbers = [2, 5, 7, 20],  intervals = [[0, 5], [1, 8], [5, 6]]
    find_inside(numbers, intervals)
        ->  inside [[True, True, False], [False, True, True], [False, True, False], [False, False, False]]
            count  [2, 2, 1, 0]

Constraints
-----------
The intervals come in any order and may overlap. n and m may be 0: with n = 4 and m = 0 the shapes are (4, 0) and (4,).

Aim for
-------
No Python loop; O(n * m) time and memory.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Take the table of intervals apart first: the starts are column 0 and the ends are column 1, each of shape (m,).",
    "The rows of the result belong to the numbers: numbers[:, None] has shape (n, 1) and meets the starts, (1, m).",
    "Two comparisons, each of shape (n, m), joined with `&`. Put parentheses around each comparison.",
    "The count: the intervals have to disappear, and they are axis 1. True counts as 1 in a sum.",
]
# <<< HIDE


def find_inside(numbers: np.ndarray, intervals: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    starts, ends = intervals[:, 0], intervals[:, 1]  # (m,) each
    value = numbers[:, None]  # (n, 1): one row per number
    inside = (starts[None, :] <= value) & (value < ends[None, :])  # (n, m)
    return inside, inside.sum(axis=1)  # the intervals disappear: (n,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * m) time. Memory: 1 byte per pair for `inside` and for each of the two comparisons.
# Without the parentheses, `a <= b & b < c` is read as `a <= (b & b) < c`, because & binds more tightly than <=. For
#   integers that is an error about the truth value of an array; for floats, & itself is not defined.
# Python's `a <= x < b` does not work on arrays either: it means `(a <= x) and (x < b)`, and `and` needs one True or False.
# If only the counts are wanted, sorting is far cheaper than comparing every pair: the number of starts <= v minus the
#   number of ends <= v, each found by binary search (np.searchsorted), O((n + m) log m) and no table. That works
#   because an interval that has ended has also started, provided no interval ends before it starts.
# The count per interval is the sum along the other axis: inside.sum(axis=0), shape (m,).
# <<< HIDE
