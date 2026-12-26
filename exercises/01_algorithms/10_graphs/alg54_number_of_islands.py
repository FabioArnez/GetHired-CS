"""alg54 · Number of Islands  (medium · 20 min)

Pattern: grid flood fill (iterative DFS/BFS) counting components   Similar: LeetCode 200
Why it matters: connected components on an implicit graph (the grid). The same flood fill
labels blobs in segmentation masks, occupancy grids and maps for robot or UAV planning.
Interviewers watch for bounds checks, a visited set, and whether you mutate the input.

Problem
-------
Implement `num_islands(grid: list[list[str]]) -> int`. The grid holds "1" (land) and "0"
(water). An island is a maximal group of land cells connected horizontally or vertically
(NOT diagonally). Cells outside the grid are water. Return the number of islands.

Do NOT modify `grid` (the caller still needs it): keep your own record of visited cells.
The grid may be empty ([] or [[]]).

Grids can be as large as 300 x 300, so a recursive flood fill can go ~90_000 calls deep and
exceed Python's recursion limit (about 1000). Use an explicit stack or a queue.

Examples
--------
    num_islands([list("11000"),
                 list("11000"),
                 list("00100"),
                 list("00011")])        ->  3
    num_islands([list("10"),
                 list("01")])           ->  2      # diagonal cells are not connected
    num_islands([])                     ->  0

Constraints
-----------
0 <= rows, cols <= 300; every row has the same length.

Aim for
-------
O(rows * cols) time and extra space.
"""

from __future__ import annotations


def num_islands(grid: list[list[str]]) -> int:
    # TODO: your code here
    raise NotImplementedError
