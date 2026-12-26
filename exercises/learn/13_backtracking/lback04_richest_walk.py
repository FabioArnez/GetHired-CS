"""lback04 · The Richest Walk  (medium · 15 min)

Lesson: Backtracking with pruning, and on a grid (learn/13_backtracking)
Kind: write it yourself.

Problem
-------
Every cell of `grid` (a list of rows of equal length) holds a number of points, 0 or more. A walk starts on
any cell that does not hold 0, and moves one cell up, down, left or right at a time. It never steps on a cell
that holds 0, never steps on a cell twice and never leaves the grid. It may stop wherever it likes. The walk
collects the points of every cell it stands on, the start cell included.

Return the largest number of points that one walk can collect, or 0 if every cell holds 0.

When the function returns, `grid` must hold the same numbers as before.

Examples
--------
    best_walk([[1, 0, 7],
               [2, 0, 6],
               [3, 4, 5]])    ->  28    (7, 6, 5, 4, 3, 2, 1: round the two zeros)

    best_walk([[0, 4, 0],
               [3, 2, 9],
               [0, 8, 0]])    ->  19    (9, 2, 8: a walk cannot take more than two arms of the cross)

    best_walk([[5]])          ->  5
    best_walk([[0, 0],
               [0, 0]])       ->  0

Constraints
-----------
1 <= rows, columns <= 4, 0 <= grid[r][c] <= 100.

Aim for
-------
A backtracking search from every possible start: mark the cell, explore its neighbours, unmark it. Say why the
cost can be exponential in the number of cells, and why the small limit makes that acceptable.

Similar: LeetCode 1219
"""

from __future__ import annotations


def best_walk(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
