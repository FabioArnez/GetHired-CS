"""lhash04 · Group Points by Diagonal  (easy · 15 min)

Lesson: Counting and grouping (learn/03_hashing)
Kind: write it yourself.

Problem
-------
Each point is a tuple `(row, col)` of integers on a grid. Two points share a diagonal when you can get from
one to the other by repeating the step "one row down and one column to the right" (or by repeating that step
backwards). So (0, 0), (2, 2) and (5, 5) share a diagonal, and so do (0, 2) and (1, 3). The other slanting
direction does not count: (2, 0) and (0, 2) are on different diagonals.

Return the points split into groups: a list with one list for every diagonal that holds at least one point.
Every point of the input appears in exactly one group, and a point that occurs twice in the input appears
twice in its group. The groups may come in any order, and so may the points inside a group.

Examples
--------
    group_by_diagonal([(0, 0), (1, 3), (2, 2), (0, 2), (5, 5)])
        ->  [[(0, 0), (2, 2), (5, 5)], [(1, 3), (0, 2)]]      (any order)
    group_by_diagonal([(2, 0), (0, 2)])   ->  [[(2, 0)], [(0, 2)]]
    group_by_diagonal([(3, 1), (3, 1)])   ->  [[(3, 1), (3, 1)]]
    group_by_diagonal([])                 ->  []

Constraints
-----------
0 <= len(points) <= 10^5. Rows and columns are integers and may be negative.

Aim for
-------
O(n) time, O(n) extra space, one pass. Do not compare points with each other.
"""

from __future__ import annotations


def group_by_diagonal(points: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    # TODO: your code here
    raise NotImplementedError
