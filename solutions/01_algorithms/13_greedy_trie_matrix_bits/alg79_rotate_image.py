"""alg79 · Rotate an Image In Place  (medium · 20 min)

Pattern: matrix index algebra: transpose + reverse rows           Similar: LeetCode 48
Why it matters: tests whether you can derive an index mapping, (r, c) -> (c, n - 1 - r), and
turn it into an in-place algorithm without an extra n x n buffer. Rotations and flips are
also the everyday data augmentations of vision and robotics perception pipelines.

Problem
-------
`matrix` is an n x n square grid (a list of n rows, each a list of n numbers). Rotate it 90
degrees CLOCKWISE, in place: modify `matrix` itself and return None. "In place" means O(1)
extra memory: the result must live in the same outer list and the same n row lists (you may
reorder the rows within the outer list), not in a freshly allocated matrix.

Examples
--------
    m = [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]
    rotate(m)      ->  None, and now m == [[7, 4, 1],
                                          [8, 5, 2],
                                          [9, 6, 3]]

    m = [[1, 2],
         [3, 4]]
    rotate(m)      ->  None, and now m == [[3, 1],
                                          [4, 2]]

Constraints
-----------
0 <= n <= 50 (an empty matrix [] stays []).

Aim for
-------
O(n^2) time, O(1) extra memory. The two-step recipe (transpose, then reverse each row) is
the easiest to get right; the four-way cycle swap is the classic alternative.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Work out where one element goes: in a clockwise rotation, the element at (r, c) moves to "
    "(c, n - 1 - r). Check it on the 3 x 3 example.",
    "That mapping is the composition of two easy in-place steps: transpose ((r, c) -> (c, r)) and "
    "then mirror each row left-right ((r, c) -> (r, n - 1 - c)).",
    "Transpose by swapping matrix[i][j] with matrix[j][i] only for j > i (otherwise you swap every "
    "pair twice and undo it), then {{call row.reverse() on every row :: call reverse(row.begin(), "
    "row.end()) on every row :: call row.reverse() on every row}}.",
]
# <<< HIDE


def rotate(matrix: list[list[int]]) -> None:
    # >>> SOLUTION
    n = len(matrix)
    # Step 1: transpose in place. Only the upper triangle (j > i): each pair is swapped once.
    for i in range(n):
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    # Step 2: mirror each row. Transpose then mirror = 90 degrees clockwise.
    for row in matrix:
        row.reverse()  # in place; `row = row[::-1]` would only rebind a local name
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Deriving it: clockwise rotation sends (r, c) -> (c, n - 1 - r). Transpose gives (c, r); then
#   mirroring the columns gives (c, n - 1 - r). Other rotations by the same algebra:
#     counter-clockwise: transpose, then reverse the ORDER of the rows (matrix.reverse()).
#     180 degrees:       reverse the order of the rows and reverse each row.
#
# Four-way cycle version (one pass, the same O(1) memory): for each layer and each offset,
#   rotate four cells at once:
#     for i in range(n // 2):
#         for j in range(i, n - 1 - i):
#             tmp = matrix[i][j]
#             matrix[i][j] = matrix[n-1-j][i]
#             matrix[n-1-j][i] = matrix[n-1-i][n-1-j]
#             matrix[n-1-i][n-1-j] = matrix[j][n-1-i]
#             matrix[j][n-1-i] = tmp
#
# Complexity: O(n^2) time, O(1) extra memory.
#
# Common bugs:
#   * Transposing over the full square (j from 0): every pair is swapped twice, nothing changes.
#   * `matrix = [list(r) for r in zip(*matrix[::-1])]`: correct values, but it rebinds a local
#     name; the caller's matrix is unchanged. `matrix[:] = ...` fixes that but allocates a new
#     n x n matrix, which is not "in place" in the memory sense.
#   * Rotating counter-clockwise by accident: always check one corner, e.g. the top-left
#     element must end up in the top-right corner.
#
# Follow-ups interviewers ask:
#   * Non-square matrix?  The shape changes (R x C -> C x R), so it cannot be done in place in a
#     list of rows; return a new matrix: [list(r) for r in zip(*matrix[::-1])].
#   * In NumPy?  np.rot90(a, k=-1) returns a view (no copy): only the strides change.
# Related: alg80 (spiral order, more index bookkeeping), alg92 (set matrix zeroes in O(1) space).
# <<< HIDE
