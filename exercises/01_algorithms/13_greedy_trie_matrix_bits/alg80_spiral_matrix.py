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


def spiral_order(matrix: list[list[int]]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
