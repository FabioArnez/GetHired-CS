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


def rotate(matrix: list[list[int]]) -> None:
    # TODO: your code here
    raise NotImplementedError
