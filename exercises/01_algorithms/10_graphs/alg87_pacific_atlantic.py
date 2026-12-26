"""alg87 · Pacific Atlantic Water Flow  (medium · 30 min)

Pattern: reverse multi-source search (uphill from each ocean), then intersect   Similar: LeetCode 417
Why it matters: "which cells can reach a target set?" is answered by ONE search that starts
from the targets and walks the edges backwards, instead of one search per cell. The same
reversal gives drainage basins on elevation maps, "can this state reach a goal?" sets in
planning, and backward reachability in model checking.

Problem
-------
Implement `pacific_atlantic(heights: list[list[int]]) -> list[list[int]]`. `heights` is an
R x C grid (R, C >= 1) of land heights. The Pacific Ocean lies along the top edge and the
left edge of the grid; the Atlantic Ocean lies along the bottom edge and the right edge.
So every cell in the top row or the left column borders the Pacific, and every cell in the
bottom row or the right column borders the Atlantic (a corner cell can border both).

Rain water on a cell can move to any of its 4 neighbours (up, down, left, right) whose
height is LESS THAN OR EQUAL TO the current cell's height, and from there onwards by the
same rule. Water on a cell that borders an ocean can flow into that ocean.

Return the coordinates [r, c] of every cell from which water can reach BOTH oceans, in any
order (the tests sort your answer). Do NOT modify `heights`.

Examples
--------
    pacific_atlantic([[1, 2],
                      [4, 3]])        ->  [[0, 1], [1, 0], [1, 1]]
        # 1 at [0, 0] borders the Pacific, but both its neighbours are higher.
    pacific_atlantic([[3, 3, 3],
                      [3, 1, 3],
                      [3, 3, 3]])     ->  every cell except [1, 1]
        # the 1 in the middle is a pit: water there cannot go anywhere.
    pacific_atlantic([[7]])           ->  [[0, 0]]

Constraints
-----------
1 <= R, C <= 200; 0 <= heights[r][c] <= 10^5. Large flat regions are allowed, so a
recursive search can go ~40_000 calls deep: use an explicit stack or a queue.

Aim for
-------
O(R * C) time and extra space. Searching downhill from every cell separately is
O((R * C)^2) in the worst case.
"""

from __future__ import annotations


def pacific_atlantic(heights: list[list[int]]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
