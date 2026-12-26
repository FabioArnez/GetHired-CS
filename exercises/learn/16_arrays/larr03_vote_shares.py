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


def shares_and_winner(votes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # 1. the total of every row, in a shape that lines up with `votes`; call it `total`
    # TODO: your code here
    raise NotImplementedError
    # 2. every number divided by the total of its own row
    shares = votes / total  # (districts, parties)
    # 3. for every row, the position of its largest number; call it `winner`
    # TODO: your code here
    raise NotImplementedError
    return shares, winner
