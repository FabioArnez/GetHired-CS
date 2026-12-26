"""lten04 · Points per Player and Round  (easy · 15 min)

Lesson: Gather and scatter (learn/18_tensors)
Kind: write it yourself.

Problem
-------
A game keeps one list of plays per player. `points` has shape (players, plays): the points of every play. `rounds` has
the same shape and says in which round the play happened (int64, counted from 0). A player may make several plays in one
round, or none.

Not every player has made the same number of plays. Places that are not used have the round -1, and whatever number
stands there in `points` means nothing.

Return a tensor of shape (players, n_rounds) with the dtype of `points`: the points that each player made in each round,
0 where there was no play. Do not change the inputs.

Examples
--------
    points = [[5, 3, 1], [4, 9, 9]]
    rounds = [[0, 2, 0], [1, -1, -1]]

    points_per_round(points, rounds, n_rounds=4)  ->  [[6, 0, 3, 0], [0, 4, 0, 0]]

Constraints
-----------
Every number in `rounds` is between -1 and n_rounds - 1. Do not loop over players or plays.

Aim for
-------
O(players * plays) time. One `scatter_add_`, after a preparation for the unused places.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Every play knows where it goes: into the row of its player, in the column of its round. That is a scatter-add along "
    "the axis of the rounds, into a table of zeros that you make yourself.",
    "-1 is not a valid position for `scatter_add_`. The unused places have to point at some real round, and add nothing.",
    "`unused = rounds < 0` is a mask. `masked_fill(unused, 0)` turns the round into 0, and the same call on `points` turns "
    "the points into 0.",
    "`table = torch.zeros(players, n_rounds, dtype=points.dtype)`, then `table.scatter_add_(1, <rounds>, <points>)`.",
]
# <<< HIDE


def points_per_round(points: torch.Tensor, rounds: torch.Tensor, n_rounds: int) -> torch.Tensor:
    # >>> SOLUTION
    unused = rounds < 0  # (players, plays)
    where = rounds.masked_fill(unused, 0)  # a position that exists ...
    amount = points.masked_fill(unused, 0)  # ... to which 0 is added
    table = torch.zeros(points.shape[0], n_rounds, dtype=points.dtype)  # (players, n_rounds)
    return table.scatter_add_(1, where, amount)  # table[p, where[p, i]] += amount[p, i]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(players * (plays + n_rounds)) time and memory for the table and the two filled copies.
# The twist: the unused places. An index has no way to say "nowhere", so they are sent to round 0 with the amount 0.
#   Filling only the rounds and not the points adds the leftovers to round 0, a mistake that raises no error.
# Another way: make the table one column longer, send the unused places to that extra column, and cut it off at the end.
#   Then `points` needs no filling.
# `masked_fill` (without an underscore) returns new tensors. `masked_fill_` would change the caller's data.
# The table needs the dtype of `points`: `scatter_add_` refuses to add int64 numbers into a float32 table. On a graphics
#   card it would also need `device=points.device`; `points.new_zeros(players, n_rounds)` takes over both.
# <<< HIDE
