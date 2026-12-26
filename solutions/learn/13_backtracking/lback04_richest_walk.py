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

# >>> HIDE
HINTS = [
    "A walk may start anywhere, so try every cell that does not hold 0 as the start and keep the best answer.",
    "Write a recursive function `walk(r, c)`: the most points a walk can collect that stands on (r, c) and "
    "goes on from there, given the cells that are already on its path.",
    "`walk(r, c)` marks (r, c), asks each of the four neighbours that is inside the grid, does not hold 0 "
    "and is not on the path, and keeps the largest of their answers (0 if there is no such neighbour). Its "
    "own answer is grid[r][c] plus that.",
    "Unmark (r, c) before `walk` returns: another walk, coming through another neighbour, may need the cell. "
    "A set of (row, column) pairs works for the marks.",
]
# <<< HIDE


def best_walk(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])
    on_path: set[tuple[int, int]] = set()  # the cells of the walk so far

    def walk(r: int, c: int) -> int:
        """The most points of a walk that stands on (r, c) and goes on from there."""
        on_path.add((r, c))  # mark
        best_after = 0  # stopping here is always allowed
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 0 and (nr, nc) not in on_path:  # check
                best_after = max(best_after, walk(nr, nc))  # explore
        on_path.remove((r, c))  # unmark: another walk may come through this cell
        return grid[r][c] + best_after

    best = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != 0:
                best = max(best, walk(r, c))
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: the first step of a walk has up to four directions and every later step up to three (it
#   cannot step back), so the number of walks can grow like 3^(number of cells): exponential. A grid of
#   3 x 3 cells without zeros needs 653 calls, 4 x 4 needs 28 512 and 5 x 5 already 3 060 417.
#   The extra space is the set and the call stack: O(rows * cols).
# The twists, against the routes of the lesson: there is no goal, so every cell is a possible end and the
#   function returns a best value (`max`) where the lesson added up counts; the walk may start anywhere, so
#   there is a loop over the starts; and a cell with 0 plays the part of a wall.
# Why not a flood fill: it would add up a whole region, and a walk cannot take a region that branches. In the
#   second example the region holds 26 points and the best walk 19.
# Why not greedy ("always step to the richest neighbour"): in [[1, 6, 1], [1, 1, 1]] the best walk takes all
#   six cells for 11 points, and no greedy walk gets more than 10.
# Marking without a set: write 0 into the cell while it is on the path and write its value back afterwards.
#   A 0 already means "do not enter", so the check needs no extra test, and the grid is restored as long as
#   the value is written back on every way out of the function.
# The grid search in the gym, alg65, uses the same mark, explore, unmark.
# <<< HIDE
