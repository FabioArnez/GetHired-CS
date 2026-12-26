"""alg57 · Rotting Oranges  (medium · 25 min)

Pattern: multi-source BFS by level on a grid                     Similar: LeetCode 994
Why it matters: many sources spreading at the same speed is one BFS that starts with ALL
of them in the queue: distance transforms of occupancy maps, fire/contamination spread,
"distance to the nearest obstacle" for robot planning. Counting BFS levels as time steps
is the other half of the idea.

Problem
-------
Implement `oranges_rotting(grid: list[list[int]]) -> int`. Each cell is 0 (empty), 1 (a
fresh orange) or 2 (a rotten orange). Every minute, each fresh orange that is 4-directionally
adjacent (up, down, left, right) to a rotten orange becomes rotten. Return the number of
minutes until no fresh orange is left, or -1 if some fresh orange can never rot. If there
are no fresh oranges at the start, the answer is 0. You may modify `grid`.

Examples
--------
    oranges_rotting([[2, 1, 1],
                     [1, 1, 0],
                     [0, 1, 1]])    ->  4
    oranges_rotting([[2, 1, 1],
                     [0, 1, 1],
                     [1, 0, 1]])    ->  -1     # the bottom-left orange is cut off
    oranges_rotting([[0, 2]])       ->  0

Constraints
-----------
1 <= rows, cols <= 200.

Aim for
-------
O(rows * cols) time. Simulating minute by minute with a full scan of the grid each minute
is O((rows * cols)^2) in the worst case.
"""

from __future__ import annotations

from collections import deque


def oranges_rotting(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
