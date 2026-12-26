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
    knight_moves(3, (0, 0), (1, 1))   ->  -1     (on a 3 x 3 board no move lands on the centre)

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

# >>> HIDE
HINTS = [
    "Nobody hands you a graph. What describes the situation completely? The square the knight stands on. That is "
    "a state, and its neighbours are the squares one move away.",
    "Write the eight moves as a table of pairs `(dr, dc)`: (-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), "
    "(2, -1), (2, 1). A neighbour is `(r + dr, c + dc)` if it lies on the board.",
    "Breadth-first search from `start`: `dist = {start: 0}`, a deque with `start`. Take a square from the front; "
    "if it is `goal`, return its distance.",
    "For each of the eight moves: if the new square is on the board (`0 <= row < n and 0 <= column < n`) and is "
    "not a key of `dist`, give it the distance plus 1 and append it. Return -1 when the queue is empty.",
]
# <<< HIDE


def knight_moves(n: int, start: tuple[int, int], goal: tuple[int, int]) -> int:
    # >>> SOLUTION
    jumps = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
    dist = {start: 0}  # a state is a square (row, column)
    queue = deque([start])
    while queue:
        square = queue.popleft()
        if square == goal:  # the first time the goal leaves the queue, its distance is final
            return dist[square]
        r, c = square
        for dr, dc in jumps:  # the rule that makes the neighbours
            nxt = (r + dr, c + dc)
            if 0 <= nxt[0] < n and 0 <= nxt[1] < n and nxt not in dist:
                dist[nxt] = dist[square] + 1
                queue.append(nxt)
    return -1  # the queue ran empty: the goal cannot be reached
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time and space. There are n^2 states, and each has at most 8 neighbours.
# The twist: no graph is given. The state is the square, the rule is the table of eight jumps, and the bounds
#   test throws out the jumps that leave the board. Everything else is the loop of the lesson.
# A square is a tuple so that it can be a key of `dist`. A list `[r, c]` cannot: it is not hashable.
# Why not depth first? A walk with a stack reaches the goal along some sequence of jumps, usually a long one.
#   And recursion that tries every sequence of jumps without a memory never ends: the knight can jump back.
# When can the answer be -1? Only on tiny boards: n = 2 (no move fits at all) and the centre of n = 3. On every
#   board with n >= 4 the knight reaches every square.
# Follow-ups an interviewer may ask: "what if some squares are blocked?" (add one test to the `if`); "what if
#   the board has no edge?" (LeetCode 1197: use symmetry to stay in one quarter, or search from both ends).
# <<< HIDE
