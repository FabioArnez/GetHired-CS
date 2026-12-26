"""larr03 · Shares of the Row Total  (easy · 8 min)

Lesson: An axis is a direction (learn/16_arrays)
Kind: complete the missing lines.

Problem
-------
`votes` has one row per district and one column per party: `votes[d, p]` is the number of votes for party p in
district d. Return two arrays:

  * `shares`, the same shape as `votes`: every number divided by the total of its own row, so that each row adds up
    to 1;
  * `winner`, shape (districts,): for every district the column number of the party with the most votes. If several
    parties have the most votes, the one with the smallest column number wins.

Examples
--------
    votes = [[1, 3, 0], [5, 2, 3]]
    shares_and_winner(votes)   ->  shares [[0.25, 0.75, 0.0], [0.5, 0.2, 0.3]],  winner [1, 0]

Constraints
-----------
Every district has at least one vote. Do not change `votes`.

Aim for
-------
No Python loop. Say the shape of every intermediate result.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "'The total of its own row': the rows stay, so the parties are the axis that is added up.",
    "votes.sum(axis=1) has shape (districts,), and that does not line up with (districts, parties).",
    "keepdims=True keeps the reduced axis with length 1: a shape of (districts, 1) lines up.",
    "`argmax` returns a position and not a value. It takes the same axis, and nothing has to line up afterwards.",
]
# <<< HIDE


def shares_and_winner(votes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # 1. the total of every row, in a shape that lines up with `votes`; call it `total`
    # >>> SOLUTION
    total = votes.sum(axis=1, keepdims=True)  # (districts, 1)
    # <<< SOLUTION
    # 2. every number divided by the total of its own row
    shares = votes / total  # (districts, parties)
    # 3. for every row, the position of its largest number; call it `winner`
    # >>> SOLUTION
    winner = votes.argmax(axis=1)  # (districts,)
    # <<< SOLUTION
    return shares, winner


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory for n numbers.
# Without keepdims the division raises an error as long as the numbers of rows and columns differ. With as many
#   districts as parties it runs and divides column j by the total of row j: wrong shares and no error. That is why
#   keepdims=True is a habit and not a repair.
# shares.argmax(axis=1) gives the same winner, because dividing a row by one positive number keeps its order.
# Shares of the column total ("where do the votes of a party come from?") need axis=0 and nothing else.
# <<< HIDE
