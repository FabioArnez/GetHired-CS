"""alg80 · Spiral Matrix  (medium · 20 min)

Pattern: shrinking boundaries (top, bottom, left, right)         Similar: LeetCode 54
Why it matters: pure index bookkeeping under pressure. Almost everyone gets the square case;
the single-row and single-column cases, where the "way back" would revisit cells, are what
separate a careful solution from a buggy one.

Problem
-------
Given an m x n matrix (a list of m rows of equal length n), return all its elements in
clockwise spiral order: along the top row left to right, down the right column, along the
bottom row right to left, up the left column, then the same on the inner rectangle, and so
on. Every element appears exactly once. Do not modify `matrix`. An empty matrix, [] or [[]],
gives [].

Examples
--------
    spiral_order([[1, 2, 3],
                  [4, 5, 6],
                  [7, 8, 9]])           ->  [1, 2, 3, 6, 9, 8, 7, 4, 5]
    spiral_order([[1, 2, 3, 4],
                  [5, 6, 7, 8],
                  [9, 10, 11, 12]])     ->  [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
    spiral_order([[1, 2, 3]])           ->  [1, 2, 3]
    spiral_order([[1], [2], [3]])       ->  [1, 2, 3]

Constraints
-----------
0 <= m, n <= 20.

Aim for
-------
O(m * n) time and O(1) extra memory besides the output (no `visited` grid).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Keep four boundaries: top, bottom, left, right (inclusive). One lap = top row, right column, "
    "bottom row reversed, left column upwards; after each side, move that boundary inwards.",
    "Loop while top <= bottom and left <= right. After walking the top row, top += 1; after the "
    "right column, right -= 1; and so on.",
    "The bug to avoid: when only one row (or one column) is left, the bottom-row (left-column) pass "
    "would walk it again. Guard those two passes with `if top <= bottom` and `if left <= right`.",
]
# <<< HIDE


def spiral_order(matrix: list[list[int]]) -> list[int]:
    # >>> SOLUTION
    if not matrix or not matrix[0]:
        return []
    out: list[int] = []
    top, bottom = 0, len(matrix) - 1  # inclusive bounds of the not-yet-visited rectangle
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):  # top row, left -> right
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):  # right column, top -> bottom
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:  # a row is still left: otherwise we would re-walk the top row
            for c in range(right, left - 1, -1):  # bottom row, right -> left
                out.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:  # a column is still left: otherwise we would re-walk the right column
            for r in range(bottom, top - 1, -1):  # left column, bottom -> top
                out.append(matrix[r][left])
            left += 1
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(m * n) time (each element appended once), O(1) extra besides the output.
#
# Common bugs:
#   * Missing the two guards: a single remaining row or column is walked a second time on the
#     way back ([[1, 2, 3]] starts 1, 2, 3, 2, 1, ...). Test 1 x n and n x 1 before you say "done".
#   * Exclusive/inclusive boundary confusion: pick inclusive bounds and say so.
#   * Crashing on [] or [[]] (len(matrix[0]) on an empty list).
#
# Alternative 1 (direction vectors + visited set): walk (dr, dc) in the order right, down, left,
#   up; turn when the next cell is outside or visited. Simple to reason about, O(m * n) extra.
# Alternative 2 (peel and rotate, Pythonic, allocates):
#     out = []
#     while matrix:
#         out += matrix[0]                              # take the top row
#         matrix = [list(r) for r in zip(*matrix[1:])][::-1]   # rotate the rest counter-clockwise
#   Neat to mention; the tests use it as the reference.
#
# Follow-ups interviewers ask:
#   * Fill an n x n matrix with 1..n^2 in spiral order (LeetCode 59)?  Same boundaries, write
#     instead of read.
#   * Counter-clockwise, or starting from another corner?  Change the order of the four passes.
#   * Spiral from the centre outwards (LeetCode 885)?  Step lengths 1, 1, 2, 2, 3, 3, ... with
#     direction vectors, skipping cells outside the grid.
# Related: alg79 (rotate an image), alg65 (grid DFS).
# <<< HIDE
