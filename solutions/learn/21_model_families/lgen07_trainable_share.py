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

# >>> HIDE
HINTS = [
    "Which value `a` belongs to an output of 0? And to an output of log 2? Undo the logarithm.",
    "The ruler from the lesson on random numbers: write u in place of F(x) and solve u = x ** a for x.",
    "x = u ** (1 / a). This is an ordinary formula of `a`, so autograd knows the way back.",
    "`a` has shape (batch,) and `u` has shape (batch, draws). Every shelf has its own `a`, so it needs the shape "
    "(batch, 1): a[:, None].",
]
# <<< HIDE


def expected_miss(log_a: torch.Tensor, u: torch.Tensor, seen: torch.Tensor) -> torch.Tensor:
    # 1. from an unbounded output of the network to a positive parameter
    # >>> SOLUTION
    a = log_a.exp()  # (batch,)
    # <<< SOLUTION

    # 2. from uniform numbers to drawn shares, as a formula of the parameter
    # >>> SOLUTION
    shares = u ** (1 / a[:, None])  # (batch, draws): solve u = x ** a for x
    # <<< SOLUTION

    # 3. compare every draw with what was seen, and average over the draws of each shelf
    off = shares - seen[:, None]  # (batch, draws)
    return (off**2).mean(dim=1)  # (batch,)


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * draws).
# The twist: there is no centre and no width. What makes the gradient pass is not the form "centre + width * noise", it
#   is that the draw is a smooth function of the parameter while the noise is held fixed. Reading a cumulative curve
#   backwards gives such a function for many distributions.
# With many draws the result approaches the exact expectation: E[x] = a / (a + 1) and E[x^2] = a / (a + 2), so the
#   expected miss is a / (a + 2) - 2 * seen * a / (a + 1) + seen^2. The tests use this. In a real model there is no such
#   formula, because a network stands between the draw and the loss, and often a single draw per example has to do.
# exp keeps the parameter positive for every output of the network. Its price: a step of the optimiser changes `a` by a
#   factor and not by an amount.
# Pitfall: u ** (1 / a) with `a` of shape (batch,) stretches along the draws. That is an error for most shapes, and a
#   wrong result without an error when batch equals draws.
# Follow-up: "what if the code is a choice among K options?" A choice has no slope. Known ways out: a smooth stand-in
#   for the choice (Gumbel-softmax), a gradient that pretends the choice was the identity (see pt05), or the
#   score-function estimator, which needs no slope but is much noisier.
# <<< HIDE
