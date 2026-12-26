"""lgraph10 · Cheapest Walk Across a Grid  (medium · 15 min)

Lesson: Weighted graphs: the cheapest route (learn/12_graphs)
Kind: write it yourself.

Problem
-------
`grid` is a list of rows of whole numbers, none of them negative. Standing on a cell costs the number in it.
A walk starts on the top-left cell and ends on the bottom-right cell, and every step goes to the cell
directly above, below, to the left or to the right. The cost of a walk is the sum of the numbers of all the
cells it stands on, the first and the last included.

Return the smallest cost that a walk can have.

The cheapest walk may have to go up or to the left to get round expensive cells.

Examples
--------
    cheapest_walk([[1, 3],
                   [1, 1]])              ->  3      (down, then right: 1 + 1 + 1)

    cheapest_walk([[1, 9, 1, 1, 1],
                   [1, 9, 1, 9, 1],
                   [1, 1, 1, 9, 1]])     ->  11     (down, along the bottom, UP the middle column,
                                                     along the top, down: eleven cells that cost 1)

    cheapest_walk([[7]])                 ->  7      (the walk is that one cell)
    cheapest_walk([[2, 0, 5]])           ->  7

Constraints
-----------
1 <= rows, columns <= 200, all rows have the same length, 0 <= grid[r][c] <= 10^6.

Aim for
-------
O(R * C * log(R * C)) time for R rows and C columns.

Similar: LeetCode 64 allows only steps to the right and down, which a table solves. Four directions do not
fit a table: no order of filling it works when a walk can turn back.
"""

from __future__ import annotations


def cheapest_walk(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
