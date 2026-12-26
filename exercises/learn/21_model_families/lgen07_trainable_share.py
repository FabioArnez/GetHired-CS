"""lgen07 · A Random Share You Can Train  (easy · 10 min)

Lesson: Models that invent: latent variables (learn/21_model_families)
Kind: complete the missing lines.

Problem
-------
A model predicts which share of the goods on a shelf will be sold today: a number between 0 and 1. It is not certain,
so for every shelf it describes a whole distribution, the one with the cumulative curve

    F(x) = x ** a        for x from 0 to 1, with a > 0

F(x) is the probability of a share of at most x. A large `a` means shares near 1, a small `a` shares near 0, and with
a = 1 every share is equally likely. The network can return any number, also a negative one, so it returns the
natural logarithm of `a`.

`u` holds uniform numbers between 0 and 1, several for each shelf. Turn each of them into a drawn share, and return for
each shelf the average squared distance between its drawn shares and the share `seen` that was observed. The gradient of
the result must reach `log_a`.

Examples
--------
    a = 2 and u = 0.25 give the share 0.5       (F(0.5) = 0.25)

    expected_miss(log_a=[log 2, 0.], u=[[0.25, 1., 0.25], [0.5, 0., 1.]], seen=[0.5, 0.])  ->  [0.0833, 0.4167]
        shelf 0: a = 2, the shares are 0.5, 1, 0.5, and their squared distances to 0.5 are 0, 0.25, 0
        shelf 1: a = 1, the shares are 0.5, 0, 1, and their squared distances to 0 are 0.25, 0, 1

Shapes
------
    log_a (batch,), u (batch, draws), seen (batch,)  ->  (batch,)

Aim for
-------
No Python loop, and no random number inside the function: all the luck comes in through `u`.
"""

from __future__ import annotations

import torch


def expected_miss(log_a: torch.Tensor, u: torch.Tensor, seen: torch.Tensor) -> torch.Tensor:
    # 1. from an unbounded output of the network to a positive parameter
    # TODO: your code here
    raise NotImplementedError

    # 2. from uniform numbers to drawn shares, as a formula of the parameter
    # TODO: your code here
    raise NotImplementedError

    # 3. compare every draw with what was seen, and average over the draws of each shelf
    off = shares - seen[:, None]  # (batch, draws)
    return (off**2).mean(dim=1)  # (batch,)
