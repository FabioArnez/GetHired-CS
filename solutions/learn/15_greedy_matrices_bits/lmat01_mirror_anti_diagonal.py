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

# >>> HIDE
HINTS = [
    "Which cells lie above the anti-diagonal? The line itself is r + c == n - 1, so above it r + c is "
    "smaller. In row r those are the columns 0, 1, ... up to, but not including, n - 1 - r.",
    "For the partner, try the corners first: (0, 0) must go to (n - 1, n - 1), and (0, 1) to (n - 2, n - 1). "
    "The row of the partner is made from c, and its column from r.",
    "The rule is (r, c) -> (n - 1 - c, n - 1 - r): swap the two indexes as for the main diagonal, and mirror "
    "each of them with `n - 1 - ...`.",
]
# <<< HIDE


def mirror_anti_diagonal(m: list[list[int]]) -> None:
    n = len(m)
    for r in range(n):
        # 1. the half: set `width` to the number of cells of row r above the anti-diagonal (r + c < n - 1)
        # >>> SOLUTION
        width = n - 1 - r
        # <<< SOLUTION
        for c in range(width):
            # 2. the partner of (r, c): the row `pr` and the column `pc` that the mirror sends it to
            # >>> SOLUTION
            pr, pc = n - 1 - c, n - 1 - r
            # <<< SOLUTION
            # 3. swap the two cells (given)
            m[r][c], m[pr][pc] = m[pr][pc], m[r][c]


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time, O(1) extra memory. There are n * (n - 1) / 2 swaps: one for each cell above the line.
# The twist was that both parts of the lesson's recipe had to be worked out again: the rule of the move,
#   (r, c) -> (n - 1 - c, n - 1 - r), and the half of the cells that the loop covers, r + c < n - 1.
# How to check a rule: a cell on the line must map to itself. With r + c == n - 1 the rule gives
#   (n - 1 - c, n - 1 - r) = (r, c). It does.
# Common bug: looping `c` over the whole row. Every pair is then swapped twice and the matrix comes back
#   unchanged, which looks as if the function did nothing.
# Common bug: `range(n - r)` for the half. It includes the cell on the line, which is swapped with itself:
#   harmless, but it shows that the boundary was guessed.
# Follow-up: "and for a matrix that is not square?" A mirror along a diagonal turns r rows and c columns into
#   c rows and r columns, so it cannot be done in place with swaps: it needs a new matrix.
# <<< HIDE
