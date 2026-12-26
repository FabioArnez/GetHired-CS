"""lrun03 · A Total for Every Row, Two Ways  (easy · 8 min)

Lesson: Change it, or make a new one? (learn/00_how_python_runs)
Kind: complete the missing lines. Both loops are given.

Problem
-------
`grid` is a list of rows, and each row is a list of integers. The rows are separate list objects.
Do the same job under the two possible contracts:

  * add_totals(grid) -> None
      Change in place. Every row of the caller's grid gets its total as one more item at its end.
      The grid and its rows stay the same objects, and nothing is returned.
  * with_totals(grid) -> list[list[int]]
      Make a new one. Return a new grid whose rows are new lists: each is a row of `grid` followed by its total.
      The caller's grid and every one of its rows must be exactly as they were before the call.

`sum(row)` gives the total of a row, and `sum([])` is 0.

Examples
--------
    grid = [[1, 2], [5]]
    add_totals(grid)
    grid                 ->  [[1, 2, 3], [5, 5]]

    grid = [[1, 2], [5]]
    with_totals(grid)    ->  [[1, 2, 3], [5, 5]]
    grid                 ->  [[1, 2], [5]]          (unchanged)

    with_totals([[]])    ->  [[0]]

Aim for
-------
One line in each gap. For each gap, decide first whether the list you touch is the caller's or your own.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "In both loops, `row` is one more name for a row object that belongs to the caller. In add_totals you are "
    "asked to change that object. In with_totals you must not.",
    "Gap 1: a list method that adds one item at the end of the list it is called on.",
    "Gap 2: `row + [sum(row)]` builds a new list and leaves `row` alone. `result` is your own new list, so "
    "changing it in place is fine.",
    "Gap 1 is `row.append(sum(row))`. Gap 2 is `result.append(row + [sum(row)])`.",
]
# <<< HIDE


def add_totals(grid: list[list[int]]) -> None:
    for row in grid:  # `row` is one more name for a row object of the caller
        # 1. change in place: put the total at the end of this same row object.
        # >>> SOLUTION
        row.append(sum(row))
        # <<< SOLUTION


def with_totals(grid: list[list[int]]) -> list[list[int]]:
    result: list[list[int]] = []  # a new outer list: it is ours, so we may change it freely
    for row in grid:
        # 2. make a new one: add to `result` a new row that ends with the total. `row` must stay as it is.
        # >>> SOLUTION
        result.append(row + [sum(row)])
        # <<< SOLUTION
    return result


# >>> HIDE
# Notes
# -----
# The twist: the lesson's examples copied a flat list. Here the caller's rows are objects of their own, so a new
#   outer list is not enough in with_totals: every row has to be a new object too.
# `append` changes the list it is called on and returns None. `+` builds a new list and leaves both operands as
#   they were. The two gaps differ only in which of the two touches the caller's row.
# Wrong versions of gap 2 that still return the right value:
#   `row.append(sum(row))` followed by `result.append(row)` gives a result made of the caller's own rows,
#   which have now grown. `new_row = row` followed by `new_row.append(...)` does the same: the assignment made
#   a second name, not a second list.
# `result.append(...)` changes a list in place inside a "make a new one" function, and that is fine: `result`
#   was built in this call and nobody else has a name for it yet.
# Cost: add_totals needs no extra memory. with_totals builds a whole second grid, so it needs as many extra
#   places as the grid has items. That is the price of leaving the input alone.
# If one row object appeared twice in the grid, add_totals would add a total to it twice (the second total
#   would include the first). That is why the statement says the rows are separate objects.
# <<< HIDE
