"""lmod09 · A Loss for Counts  (easy · 10 min)

Lesson: Losses and normalisation from the formula (learn/19_training)
Kind: complete the missing lines.

Problem
-------
A model predicts how often something happens: calls per hour, photons per pixel. The usual assumption for such counts
is the Poisson distribution: if `rate` calls are expected, then k calls have the probability

    P(k) = rate**k * exp(-rate) / k!            so   -log P(k) = rate - k * log(rate) + log(k!)

A network can return any number, also a negative one, but a rate must be positive. So the network returns the LOG of the
rate, `log_rate`, and that is what the loss takes.

`count` holds the observed counts, in the same shape as `log_rate`. `weight` (the same shape again, or None for "all
weights 1") says how much each cell counts; a mask of ones and zeros is the special case that leaves cells out. Return

  * reduction="none": the loss of every cell times its weight, in the shape of `log_rate`;
  * reduction="sum":  the sum of these;
  * reduction="mean": the weighted mean. Doubling all weights must not change it, and a cell of weight 0 must have no
    influence on it, as if it were not there.

Examples
--------
    poisson_nll(torch.zeros(1, 2), torch.tensor([[0., 1.]]), reduction="none")   ->  [[1., 1.]]
        (rate 1: a count of 0 and a count of 1 both have the probability exp(-1))
    poisson_nll(torch.zeros(2), torch.tensor([0., 4.]))                          ->  2.5890
        (the losses are 1 and 1 + log(24) = 4.1781)
    poisson_nll(torch.zeros(2), torch.tensor([0., 4.]), torch.tensor([1., 0.]))  ->  1.0

Shapes
------
    log_rate, count, weight: all the same shape, any number of axes.
    The weights are at least 0 and at least one of them is positive.

Aim for
-------
No Python loop, and no `log` of a rate: a rate of exp(-200) is 0 in float32.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Rewrite the formula in terms of what you are given: `rate` is `log_rate.exp()`, and `log(rate)` is `log_rate`.",
    "The last term is given as `log_factorial`. The loss of every cell: rate - count * log_rate + log_factorial.",
    "The mean of [1, 9] with the weights [1, 0] is 1, and with the weights [2, 2] it is 5. Which number do you divide "
    "the weighted sum by in each case?",
    "`weighted.sum() / weight.sum()`. A plain `weighted.mean()` would also count the cells of weight 0.",
]
# <<< HIDE


def poisson_nll(
    log_rate: torch.Tensor, count: torch.Tensor, weight: torch.Tensor | None = None, reduction: str = "mean"
) -> torch.Tensor:
    if weight is None:
        weight = torch.ones_like(log_rate)
    if not log_rate.shape == count.shape == weight.shape:  # refuse shapes that would silently broadcast
        raise ValueError(f"shapes differ: {tuple(log_rate.shape)}, {tuple(count.shape)}, {tuple(weight.shape)}")
    count = count.to(log_rate.dtype)
    log_factorial = torch.lgamma(count + 1)  # log(count!), the same shape as count

    # 1. the loss of every cell, from the formula and without a log of the rate
    # >>> SOLUTION
    per_cell = log_rate.exp() - count * log_rate + log_factorial
    # <<< SOLUTION

    # 2. weight the cells and reduce
    weighted = per_cell * weight
    if reduction == "none":
        return weighted
    if reduction == "sum":
        return weighted.sum()
    # 3. the mean: divide by the right number
    # >>> SOLUTION
    return weighted.sum() / weight.sum()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(number of cells).
# The network returns the log of the rate for the same reason that a classifier returns raw scores: every real number is
#   allowed, and the log in the loss disappears instead of meeting a rate that underflowed to 0.
# The gradient with respect to log_rate is rate - count: "predicted minus observed", the same form as in cross-entropy.
# log(k!) does not depend on the model, so it changes the value of the loss and no gradient. torch's own
#   F.poisson_nll_loss leaves it out unless full=True (and then uses an approximation); compare values with care.
# The twist: "mean" means "divide by the sum of the weights". F.cross_entropy with class weights does this as well.
#   weighted.mean() divides by all cells, so the loss would shrink as more cells are masked out.
# Follow-up: "the counts vary more than a Poisson distribution allows": let the model predict a second number for the
#   spread, for example with the negative binomial distribution.
# <<< HIDE
