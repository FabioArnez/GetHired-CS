"""lcpp02 · Add a Total to Every Row  (easy · 10 min)

Lesson: Copies and references (learn/00c_how_cpp_runs)
Kind: write it yourself.

Problem
-------
`rows` is a list of lists of integers. `add_row_totals(rows)` changes it in place: at the end of every row it adds the sum
of that row. An empty row gets a 0. The function returns nothing.

Examples
--------
    rows = [[1, 2], [5], []];  add_row_totals(rows)   ->  rows is now [[1, 2, 3], [5, 5], [0]]

Constraints
-----------
Every sum fits in a 32-bit integer.

Aim for
-------
O(number of cells) time, O(1) extra space besides the new cells. Do not copy the rows.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Two loops: one over the rows, one over the numbers of a row.",
    "The row in the outer loop must be the original: `for (auto& row : rows)`.",
    "Add up the row first, and call `push_back` once the inner loop has finished.",
]
# <<< HIDE


def add_row_totals(rows: list[list[int]]) -> None:
    # >>> SOLUTION
    for row in rows:
        row.append(sum(row))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(number of cells) time.
# In Python the loop variable `row` is the row itself, not a copy, so append changes it.
# <<< HIDE
