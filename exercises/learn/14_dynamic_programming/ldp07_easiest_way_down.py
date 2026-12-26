"""ldp07 · The Easiest Way Down a Slope  (easy · 10 min)

Lesson: Tables with rows and columns: grids and two strings (learn/14_dynamic_programming)
Kind: complete the missing lines. The table, the base cases and the loops are given.

Problem
-------
`slope` is a grid of whole numbers from 0 upwards: `slope[r][c]` is the effort of crossing the cell in row `r`
and column `c`. A skier starts on any cell of the top row and stops on any cell of the bottom row. Every move
goes one row down: straight down, or down and one column to the left, or down and one column to the right, and
never outside the grid.

Return the smallest total effort of a way down. Every cell the skier stands on counts, the first and the last
one included.

Examples
--------
    easiest_way_down([[5, 1, 7],
                      [4, 8, 2],
                      [9, 3, 6]])   ->  6     the 1, then the 2, then the 3
    easiest_way_down([[4, 2, 9]])   ->  2     one row: start on its cheapest cell
    easiest_way_down([[3], [5]])    ->  8     one column: straight down
    easiest_way_down([[9, 9, 1],
                      [1, 9, 9]])   ->  10    the two 1s are too far apart for one move

Aim for
-------
O(rows * cols) time and space: every cell is worked out once, from at most three cells of the row above.

Similar: LeetCode 931
"""

from __future__ import annotations


def easiest_way_down(slope: list[list[int]]) -> int:
    rows, cols = len(slope), len(slope[0])
    # 1. What does a cell mean? dp[r][c] is the smallest effort of a way from the top row down to cell (r, c).
    dp = [[0] * cols for _ in range(rows)]
    # 3. Where does it start? A way may start on any cell of the top row.
    for c in range(cols):
        dp[0][c] = slope[0][c]
    # 4. In which order is it filled? Row by row, so that the row above is finished.
    for r in range(1, rows):
        for c in range(cols):
            # 2. Which earlier cells does it need? The cell above, and the cells above-left and above-right
            #    when their column is inside the grid. Add slope[r][c] to the smallest of them.
            # TODO: your code here
            raise NotImplementedError
    # 5. Where is the answer? A way may stop on any cell of the bottom row.
    # TODO: your code here
    raise NotImplementedError
