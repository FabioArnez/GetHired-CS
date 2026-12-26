"""latt11 · Keep What Comes Near the Best  (easy · 8 min)

Lesson: Choosing the next token (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
Before a token is drawn, the tail of its distribution is cut off. This rule measures every token against the best one: a
token is kept if its probability is at least `ratio` times the largest probability of its row. With ratio = 0.1, everything
that is at least a tenth as probable as the best token stays.

`p` has shape (batch, vocab). Every row holds the probabilities for one text and adds up to 1. Return a tensor of the same
shape: 0 for the tokens that are cut off, and the others shared out again, so that every row adds up to 1.

Examples
--------
    near_the_best([[0.5, 0.25, 0.125, 0.125]], ratio=0.5)   ->  [[0.6667, 0.3333, 0., 0.]]
        (the limit is 0.25: two tokens stay, and they add up to 0.75)
    near_the_best([[0.5, 0.25, 0.125, 0.125]], ratio=0.75)  ->  [[1., 0., 0., 0.]]
    near_the_best([[0.25, 0.25, 0.25, 0.25]], ratio=0.75)   ->  unchanged: all four are as good as the best

Shapes
------
    p (batch, vocab) float, ratio a number above 0 and at most 1  ->  (batch, vocab)

Aim for
-------
No loop over texts or tokens. Every row has a limit of its own.
"""

from __future__ import annotations

import torch


def near_the_best(p: torch.Tensor, ratio: float) -> torch.Tensor:
    # 1. which tokens stay: a mask of True and False, shape (batch, vocab)
    # TODO: your code here
    raise NotImplementedError
    # 2. cut off the others and share out again
    # TODO: your code here
    raise NotImplementedError
