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


def add_totals(grid: list[list[int]]) -> None:
    for row in grid:  # `row` is one more name for a row object of the caller
        # 1. change in place: put the total at the end of this same row object.
        # TODO: your code here
        raise NotImplementedError


def with_totals(grid: list[list[int]]) -> list[list[int]]:
    result: list[list[int]] = []  # a new outer list: it is ours, so we may change it freely
    for row in grid:
        # 2. make a new one: add to `result` a new row that ends with the total. `row` must stay as it is.
        # TODO: your code here
        raise NotImplementedError
    return result
