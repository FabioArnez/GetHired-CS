"""lgraph06 · Fewest Moves of a Knight  (medium · 15 min)

Lesson: Breadth-first search: the fewest steps (learn/12_graphs)
Kind: write it yourself.

Problem
-------
A chess knight stands alone on a board of `n` rows and `n` columns. A square is a pair `(row, column)`, both
counted from 0. One move takes the knight two squares along a row or a column and then one square to the side,
so it has up to eight moves, and it must land on the board:

    . x . x .
    x . . . x
    . . K . .        the knight K can move to every square marked x
    x . . . x
    . x . x .

Implement `knight_moves(n, start, goal)`: the smallest number of moves that takes the knight from the square
`start` to the square `goal`, or -1 if it can never get there.

Examples
--------
    knight_moves(8, (0, 0), (1, 2))   ->  1
    knight_moves(8, (0, 0), (0, 1))   ->  3      (the square next door is three moves away)
    knight_moves(8, (0, 0), (7, 7))   ->  6
    knight_moves(8, (3, 3), (3, 3))   ->  0
    knight_moves(3, (0, 0), (1, 1))   ->  -1     (on a 3 x 3 board no move lands on the center)

Constraints
-----------
1 <= n <= 300. Both squares are on the board and are given as tuples.

Aim for
-------
O(n^2) time and space: every square joins the queue at most once.

Similar: LeetCode 1197
"""

from __future__ import annotations

from collections import deque


def knight_moves(n: int, start: tuple[int, int], goal: tuple[int, int]) -> int:
    # TODO: your code here
    raise NotImplementedError
