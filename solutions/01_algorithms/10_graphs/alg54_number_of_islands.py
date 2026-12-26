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
{{exceed Python's recursion limit (about 1000) :: overflow the call stack}}. Use an explicit stack or a queue.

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

# >>> HIDE
HINTS = [
    "Scan the grid. When you meet a land cell that no earlier island has claimed, you have found "
    "a new island. What must you do before continuing the scan?",
    "Flood fill: from that cell, visit every land cell reachable through up/down/left/right moves "
    "and mark it as seen, so the scan never counts it again.",
    "Use {{seen = [[False] * cols for _ in range(rows)] :: vector<vector<bool>> seen(rows, "
    "vector<bool>(cols)) :: seen = vec![vec![false; cols]; rows]}} and a stack of cells. Mark a cell "
    "as seen when you PUSH it (not when you pop it), so no cell is pushed twice.",
]
# <<< HIDE


def num_islands(grid: list[list[str]]) -> int:
    # >>> SOLUTION
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    seen = [[False] * cols for _ in range(rows)]  # our own marks; the caller's grid stays untouched
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1" or seen[r][c]:
                continue
            islands += 1  # unclaimed land: a new island. Now claim all of it.
            seen[r][c] = True
            stack = [(r, c)]
            while stack:
                i, j = stack.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < rows and 0 <= nj < cols and grid[ni][nj] == "1" and not seen[ni][nj]:
                        seen[ni][nj] = True  # mark on push: each cell enters the stack at most once
                        stack.append((ni, nj))
    return islands
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(R * C) time (each cell is pushed at most once, and has 4 neighbours),
#   O(R * C) extra space for `seen` and the stack in the worst case (all land).
#
# Pitfalls:
#   * Recursion: `def dfs(i, j): ... dfs(i + 1, j) ...` is the textbook version, but on a
#     300 x 300 all-land grid it recurses up to 90_000 deep and raises RecursionError in Python.
#     Explicit stack (DFS) or deque (BFS) avoids it; the traversal order does not matter here.
#   * Marking visited when POPPING instead of when PUSHING: still correct, but a cell can be
#     pushed up to 4 times, so the stack grows larger. Mark on push.
#   * Sinking islands by writing "0" into the grid is the common LeetCode trick. Mention it, but
#     it destroys the caller's data; copy the grid first or use a seen set.
#   * "1" vs 1: the cells are strings here. Comparing with the int 1 finds no land at all.
#   * Bounds: check 0 <= ni < rows and 0 <= nj < cols BEFORE indexing (negative indices wrap
#     around in Python instead of raising!).
#
# Union-find alternative: one set per land cell, union with the right and down land neighbours,
# count the roots. Same complexity, and it supports adding land incrementally (LeetCode 305,
# Number of Islands II) where a flood fill would restart every time.
#
# Follow-ups interviewers like:
#   * Size of the largest island (LeetCode 695)? Count cells during each flood fill.
#   * 8-connectivity? Loop over dr, dc in {-1, 0, 1}^2 minus (0, 0) (see alg58).
#   * Grid too big for memory? Process row by row with union-find over two rows at a time.
# Related: alg57 (multi-source BFS on a grid), alg58 (BFS shortest path on a grid),
# alg60 (union-find).
# <<< HIDE
