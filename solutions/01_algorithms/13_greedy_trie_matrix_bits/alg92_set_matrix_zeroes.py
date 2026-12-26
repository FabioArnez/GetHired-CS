"""alg92 · Set Matrix Zeroes  (medium · 20 min)

Pattern: in-place markers (row 0 and column 0 as flag storage)   Similar: LeetCode 73
Why it matters: a matrix problem where the obvious one-pass idea corrupts its own input: a 0
you wrote looks exactly like a 0 you found. It tests read-before-write discipline and whether
you can move O(R + C) bookkeeping into the matrix itself, the same care that in-place array
and tensor updates need.

Problem
-------
`matrix` is an R x C grid of integers (a list of R rows, each a list of C ints). Modify it in
place so that every row that contains a 0 in the ORIGINAL matrix, and every column that
contains a 0 in the original matrix, becomes all zeros. Zeros that you write do not spread any
further. Return None, and keep the result in the same row lists (do not build a new matrix).

Examples
--------
    m = [[5, 1, 2],
         [3, 0, 4],
         [6, 7, 8]]
    set_zeroes(m)   ->  None, and now m == [[5, 0, 2],
                                            [0, 0, 0],
                                            [6, 0, 8]]

    m = [[1, 2, 3, 4],
         [0, 5, 6, 7],
         [8, 9, 1, 0]]
    set_zeroes(m)   ->  None, and now m == [[0, 2, 3, 0],
                                            [0, 0, 0, 0],
                                            [0, 0, 0, 0]]

Constraints
-----------
1 <= R, C <= 500, values are arbitrary ints.

Aim for
-------
O(R * C) time and O(1) extra space. Start from the O(R + C) version with two sets, then store
the marks in the first row and the first column of the matrix, plus one extra flag.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Clearing a row and a column as soon as you meet a 0 goes wrong: later in the scan, the zeros you "
    "wrote look like original zeros. First record WHICH rows and columns to clear, then clear them.",
    "Two sets, zero_rows and zero_cols, give O(R + C) extra space. For O(1), keep the mark of row r in "
    "matrix[r][0] and the mark of column c in matrix[0][c].",
    "matrix[0][0] cannot mark both row 0 and column 0: let it mark row 0 and keep a boolean for column 0 "
    "(computed before anything is overwritten). Clear the inner cells (r, c >= 1) from the marks first, "
    "then row 0, then column 0.",
]
# <<< HIDE


def set_zeroes(matrix: list[list[int]]) -> None:
    # >>> SOLUTION
    R, C = len(matrix), len(matrix[0])
    # The corner matrix[0][0] can hold only one mark: it marks row 0, and this flag column 0.
    col0_has_zero = any(matrix[r][0] == 0 for r in range(R))
    # Pass 1 (read): the mark of row r lives in matrix[r][0], that of column c in matrix[0][c].
    # Overwriting those cells loses nothing: a cell is set to 0 only when its row or column is
    # going to be cleared anyway, and column 0's original zeros are already in the flag.
    for r in range(R):
        for c in range(1, C):
            if matrix[r][c] == 0:
                matrix[r][0] = 0
                matrix[0][c] = 0
    # Pass 2 (write): the inner cells first, while row 0 and column 0 still hold the marks.
    for r in range(1, R):
        for c in range(1, C):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
    if matrix[0][0] == 0:  # row 0 had a zero (possibly at [0][0] itself)
        for c in range(C):
            matrix[0][c] = 0
    if col0_has_zero:  # last: this writes matrix[0][0], which the step above still had to read
        for r in range(R):
            matrix[r][0] = 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Start with the O(R + C)-memory version and say it out loud; it is already correct:
#     rows = {r for r in range(R) for c in range(C) if matrix[r][c] == 0}
#     cols = {c for r in range(R) for c in range(C) if matrix[r][c] == 0}
#     for r in range(R):
#         for c in range(C):
#             if r in rows or c in cols:
#                 matrix[r][c] = 0
#   Then: "the marks can live inside the matrix itself", which gives O(1) extra space.
#
# The cascade bug: clearing a row and a column the moment you find a 0, while still scanning.
#   The zeros you wrote are found later too, and each clears another row and column: a single
#   0 in the top-left corner wipes the whole matrix. Every correct version first finishes
#   READING the original zeros, then writes.
#
# Why row 0 and column 0 need care in the marker trick:
#   * They are storage, so they are cleared LAST. Clearing them first would set marks that
#     were never there, and the inner cells would then be cleared wrongly.
#   * The corner matrix[0][0] belongs to both. If it marked both, a 0 anywhere in row 0 would
#     also clear column 0 (and vice versa). So it marks row 0 only, and a boolean, computed
#     before pass 1, remembers whether column 0 had a 0.
#   * Clear row 0 before column 0: clearing column 0 writes a 0 into the corner, which would
#     then be read as "row 0 had a zero".
#   (The mirror-image choice, the corner for column 0 and a flag for row 0, works the same way.)
#
# Complexity: O(R * C) time (two passes), O(1) extra space.
#
# Follow-ups interviewers ask:
#   * One pass?  Not with a single read-and-write sweep: a cell's final value depends on its
#     whole row and column, which the sweep has not finished reading when it reaches the cell.
#   * Huge, sparse matrix stored as the list of its zero positions?  Build the two sets from
#     that list directly and never materialize the dense grid.
#   * NumPy?  zr = (a == 0).any(axis=1); zc = (a == 0).any(axis=0); a[zr, :] = 0; a[:, zc] = 0
#     (both masks are computed from the original before any write).
#   * Game of Life in place (LeetCode 289) uses the same idea: store the new state in spare
#     bits of each cell, so that reads still see the old state.
# Related: alg79 (rotate an image in place), alg80 (spiral matrix: index bookkeeping).
# <<< HIDE
