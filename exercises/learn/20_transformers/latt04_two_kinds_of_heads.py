"""latt04 · Two Kinds of Heads  (medium · 15 min)

Lesson: Heads and masks (learn/20_transformers)
Kind: write it yourself.

Problem
-------
One sequence of T positions, several heads. `scores` has shape (heads, T, T): scores[h, i, j] is the score that head h
gives to position j when position i looks. Who may look at whom depends on three given tables, all of dtype bool:

  * `rule`, shape (T, T): rule[i, j] is True if position i may look at position j.
  * `strict`, shape (heads,): a head with True obeys `rule`. A head with False ignores it.
  * `real`, shape (T,): False for filler. No head may look at filler, whether it is strict or not.

There is one exception, and it is stronger than everything above: **every position may always look at itself**, in every
head, also if it is filler or if `rule` forbids it.

Return the shares, shape (heads, T, T): for every head and every looking position, the softmax of its scores over the
positions it may look at, and exactly 0 for all others. Do not change the inputs.

Example
-------
    scores = zeros of shape (2, 3, 3), so all allowed positions get equal shares
    rule   = [[True,  False, False],         look back only
              [True,  True,  False],
              [True,  True,  True ]]
    strict = [True, False]
    real   = [False, True, True]             position 0 is filler

    shares(scores, rule, strict, real)
        ->  [[[1, 0, 0], [0, 1,   0  ], [0, 1/2, 1/2]],        head 0 is strict
             [[1/3, 1/3, 1/3], [0, 1/2, 1/2], [0, 1/2, 1/2]]]  head 1 is not

Constraints
-----------
heads and T are at least 1, and the scores are finite. Do not loop over heads or positions.

Aim for
-------
O(heads * T * T) time. First build one table `allowed` of shape (heads, T, T). For each of the rules say which axes it
depends on, and whether it is joined with "and" or with "or".
"""

from __future__ import annotations

import torch


def shares(scores: torch.Tensor, rule: torch.Tensor, strict: torch.Tensor, real: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
