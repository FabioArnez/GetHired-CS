"""alg58 · Shortest Path in a Binary Matrix  (medium · 25 min)

Pattern: BFS shortest path on an unweighted grid (8 directions)   Similar: LeetCode 1091
Why it matters: BFS is THE shortest-path algorithm when every move costs the same. Grid
path planning (occupancy grids for robots and drones) is a natural setting, and the
interview checks the details: 8 neighbours, blocked start/goal, counting cells vs moves,
and marking cells as visited at the right moment.

Problem
-------
Implement `shortest_path_binary_matrix(grid: list[list[int]]) -> int` for an n x n grid of
0s (free) and 1s (blocked). A path goes from the top-left cell (0, 0) to the bottom-right
cell (n - 1, n - 1) through free cells only, moving to any of the 8 neighbouring cells
(horizontal, vertical or diagonal) at each step.

Return the LENGTH of the shortest such path, measured as the number of cells it visits,
including both the start and the end cell. Return -1 if no path exists (including when the
start or the end cell is blocked). You may modify `grid`.

Examples
--------
    shortest_path_binary_matrix([[0, 1],
                                 [1, 0]])        ->  2      # one diagonal step
    shortest_path_binary_matrix([[0, 0, 0],
                                 [1, 1, 0],
                                 [1, 1, 0]])     ->  4
    shortest_path_binary_matrix([[1, 0, 0],
                                 [1, 1, 0],
                                 [1, 1, 0]])     ->  -1     # the start is blocked
    shortest_path_binary_matrix([[0]])           ->  1

Constraints
-----------
1 <= n <= 100.

Aim for
-------
O(n^2) time and space: each cell is visited at most once.
"""

from __future__ import annotations

from collections import deque


def shortest_path_binary_matrix(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
