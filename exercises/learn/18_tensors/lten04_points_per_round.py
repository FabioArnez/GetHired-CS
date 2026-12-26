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


def points_per_round(points: torch.Tensor, rounds: torch.Tensor, n_rounds: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
