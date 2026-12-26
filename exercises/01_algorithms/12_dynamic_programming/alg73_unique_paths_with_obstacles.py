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
1 <= rows, cols <= 100. The count can exceed 64 bits; Python ints are fine.

Aim for
-------
O(rows * cols) time. Then say how to use O(cols) memory (one row).
"""

from __future__ import annotations


def unique_paths_with_obstacles(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
