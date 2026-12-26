"""lmat01 · Mirror Along the Anti-Diagonal, In Place  (easy · 10 min)

Lesson: Matrices: rows, columns, mirrors and layers (learn/15_greedy_matrices_bits)
Kind: complete the missing lines. The two loops and the swap are given.

Problem
-------
`m` is a square matrix: a list of n rows, each a list of n values. Mirror it along its anti-diagonal, the
line from the top-right corner to the bottom-left corner. The cells on that line stay where they are, and
every other cell changes places with the cell at the same distance on the other side of the line: the
top-left corner with the bottom-right corner, and so on.

Change `m` in place and return None. Use O(1) extra memory: swap cells, and build no second matrix.

Examples
--------
    m = [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]
    mirror_anti_diagonal(m)    ->  None, and now m == [[9, 6, 3],
                                                       [8, 5, 2],
                                                       [7, 4, 1]]

    m = [[1, 2],
         [3, 4]]
    mirror_anti_diagonal(m)    ->  None, and now m == [[4, 2],
                                                       [3, 1]]

    m = [[5]]                  stays [[5]], and [] stays []

Constraints
-----------
0 <= n <= 200.

Aim for
-------
O(n^2) time, O(1) extra memory, and exactly one swap for every pair of cells.
"""

from __future__ import annotations


def mirror_anti_diagonal(m: list[list[int]]) -> None:
    n = len(m)
    for r in range(n):
        # 1. the half: set `width` to the number of cells of row r above the anti-diagonal (r + c < n - 1)
        # TODO: your code here
        raise NotImplementedError
        for c in range(width):
            # 2. the partner of (r, c): the row `pr` and the column `pc` that the mirror sends it to
            # TODO: your code here
            raise NotImplementedError
            # 3. swap the two cells (given)
            m[r][c], m[pr][pc] = m[pr][pc], m[r][c]
