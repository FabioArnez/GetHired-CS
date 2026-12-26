"""lmat02 · One Step of the Fire  (easy · 15 min)

Lesson: Matrices: rows, columns, mirrors and layers (learn/15_greedy_matrices_bits)
Kind: write it yourself.

Problem
-------
`forest` is a grid: a list of rows, each a list of one-character strings. A cell holds

    "T"   a tree
    "F"   a tree that is on fire
    "."   bare ground

In one step the fire spreads: every tree that has a burning cell directly above it, below it, to its left or
to its right catches fire. Cells that burn keep burning, bare ground stays bare, and diagonal neighbours do
not count. Only the cells that burn at the START of the step spread the fire: a tree that catches fire in
this step does not set its own neighbours alight until the next step.

Return the forest after one step as a NEW grid, a new list of new rows. The grid that was passed in must be
exactly as it was before the call.

Examples
--------
    fire_step([["F", "T", "T", "T"]])   ->  [["F", "F", "T", "T"]]      one cell further, not the whole row

    fire_step([["T", "T", "T"],             [["T", "F", "T"],
               ["T", "F", "T"],     ->       ["F", "F", "F"],
               [".", "T", "T"]])             [".", "F", "T"]]

    fire_step([["F", ".", "T"]])        ->  [["F", ".", "T"]]           bare ground stops the fire
    fire_step([])                       ->  []

Constraints
-----------
0 <= rows <= 200. All rows have the same length, between 1 and 200.

Aim for
-------
O(rows * cols) time. Decide where the old values live while you write the new ones, and check every
neighbour against the edges of the grid before you index.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Every new value depends on OLD neighbours. If you write an F into the grid you are reading, a later "
    "cell takes it for a fire that burnt at the start. Keep reading and writing apart.",
    "The task asks for a new grid anyway: make a copy with new rows, `[list(row) for row in forest]`, read "
    "only from `forest` and write only into the copy.",
    "For each burning cell of `forest`, look at the four cells (r - 1, c), (r + 1, c), (r, c - 1) and "
    "(r, c + 1). Use one only if `0 <= nr < rows and 0 <= nc < cols`.",
    "Without that test `forest[r - 1]` with r == 0 is the LAST row, and the fire jumps across the grid. If "
    "the neighbour holds \"T\" in `forest`, set it to \"F\" in the copy.",
]
# <<< HIDE


def fire_step(forest: list[list[str]]) -> list[list[str]]:
    # >>> SOLUTION
    rows = len(forest)
    cols = len(forest[0]) if rows else 0
    new = [list(row) for row in forest]  # written to; `forest` is only read, so its values stay old
    for r in range(rows):
        for c in range(cols):
            if forest[r][c] != "F":
                continue
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                # inside the grid? A negative index would not raise: it would read from the far side.
                if 0 <= nr < rows and 0 <= nc < cols and forest[nr][nc] == "T":
                    new[nr][nc] = "F"
    return new
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(rows * cols) time: every cell is read once and has at most four neighbours.
#   O(rows * cols) extra memory for the new grid, which the task asks for.
# The twist was that the lesson's example had one neighbour, on one side, and here there are four. No
#   walking order saves a single in-place pass any more, so the old values need a home: here it is the
#   caller's grid, which stays untouched while the copy is written.
# The two classic bugs, both caught by the tests:
#   - reading from the copy. Then ["F", "T", "T", "T"] becomes all F in one step, a chain reaction.
#   - no test against the edges. `forest[-1]` is the last row, so a fire in the top row lights the bottom
#     row. An index that is too large raises IndexError, but one that is too small is silently wrong.
# `list(forest)` is not enough for the copy: it is a new outer list that shares the rows, and writing into
#   it would change the caller's grid (the lesson "Change it, or make a new one?").
# The pairs (-1, 0), (1, 0), (0, -1), (0, 1) are a "direction table": one loop in place of four copies of
#   the same if-statement. You can also scan the trees and ask whether a neighbour burns: the same cost.
# Follow-up: "in place, with O(1) extra memory?" Mark the new fires with a fourth letter, say "N", which the
#   test `== "F"` does not see, and turn every "N" into "F" in a second pass.
# Follow-up: "how many steps until nothing changes?" Calling this function in a loop costs a full scan per
#   step. The module on graphs has a search that answers it in one pass over the cells.
# <<< HIDE
