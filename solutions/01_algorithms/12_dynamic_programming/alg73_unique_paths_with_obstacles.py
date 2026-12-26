"""alg73 · Unique Paths with Obstacles  (medium · 20 min)

Pattern: 2-D grid DP (counting), then a single rolling row       Similar: LeetCode 63
Why it matters: the most visual DP. Each cell's count is the sum of the counts that flow
into it, which makes base cases (first row, first column, blocked cells) easy to reason
about out loud. The same "sum over incoming edges" is path counting on any DAG.

Problem
-------
`grid` is a rectangle of 0s (free) and 1s (obstacle). A robot starts in the top-left cell
and must reach the bottom-right cell, moving only right or down, never onto an obstacle.
Return the number of distinct paths. If the start or the goal is an obstacle the answer is
0. Do not modify `grid`.

Examples
--------
    unique_paths_with_obstacles([[0, 0, 0, 0],
                                 [0, 1, 0, 0],
                                 [0, 0, 0, 0]])   ->  4      10 paths without the obstacle, 6 go through it
    unique_paths_with_obstacles([[0, 0],
                                 [1, 0]])         ->  1
    unique_paths_with_obstacles([[0, 0, 0]])      ->  1
    unique_paths_with_obstacles([[1]])            ->  0

Constraints
-----------
1 <= rows, cols <= 100. {{The count can exceed 64 bits; Python ints are fine. :: The count fits in 64 bits.}}

Aim for
-------
O(rows * cols) time. Then say how to use O(cols) memory (one row).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The last move into cell (r, c) came either from above (r - 1, c) or from the left (r, c - 1).",
    "paths[r][c] = 0 if the cell is blocked, else paths[r - 1][c] + paths[r][c - 1] (treat "
    "out-of-grid neighbours as 0). paths[0][0] = 1 if the start is free.",
    "Fill the table row by row, left to right, so both neighbours are ready. Return the last cell.",
]
# <<< HIDE


def unique_paths_with_obstacles(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])
    paths = [[0] * cols for _ in range(rows)]  # paths[r][c] = number of paths from (0, 0) to (r, c)
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                continue  # blocked: no path ends here (the table already holds 0)
            if r == 0 and c == 0:
                paths[r][c] = 1  # base case: the empty path
                continue
            from_above = paths[r - 1][c] if r > 0 else 0
            from_left = paths[r][c - 1] if c > 0 else 0
            paths[r][c] = from_above + from_left
    return paths[rows - 1][cols - 1]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(R * C) time and space; O(C) space with one row:
#     row = [0] * cols
#     row[0] = 1 if grid[0][0] == 0 else 0
#     for r in range(rows):
#         for c in range(cols):
#             if grid[r][c] == 1:
#                 row[c] = 0
#             elif c > 0:
#                 row[c] += row[c - 1]   # row[c] still holds "above"; row[c - 1] is already "left"
#     return row[-1]
#   Only the current row and the one above are ever read: that is the whole trick.
#
# Common bugs:
#   * Initialising the whole first row and column to 1: wrong as soon as an obstacle sits in
#     them (everything after the obstacle is unreachable).
#   * Forgetting the blocked start (answer 0) or blocked goal.
#   * Writing into `grid` to save memory: the problem said not to (and interviewers notice).
#
# Without obstacles the answer is C(R + C - 2, R - 1): choose which of the R + C - 2 moves
#   are "down". Handy as a sanity check, and as a follow-up ("can you do it in O(1) space?").
#
# Follow-ups interviewers ask:
#   * Minimum-cost path instead of the count (LeetCode 64)?  Same table with
#     cost[r][c] = grid[r][c] + min(above, left): the worked example in this group's README.
#   * Moves in 4 directions?  No longer a DAG: a path can turn back, so there is no evaluation
#     order and no simple DP. Counting simple paths in a general graph is #P-complete; for small
#     grids you backtrack (alg65), and for SHORTEST paths you use BFS / Dijkstra.
#   * Answer modulo 10^9 + 7?  Reduce at each addition.
# Related: alg71 and alg74 (2-D tables over two prefixes), alg67 (1-D counting).
# <<< HIDE
