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


def set_zeroes(matrix: list[list[int]]) -> None:
    # TODO: your code here
    raise NotImplementedError
