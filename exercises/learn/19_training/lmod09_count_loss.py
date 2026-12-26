"""lmod09 · A Loss for Counts  (easy · 10 min)

Lesson: Losses and normalization from the formula (learn/19_training)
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
    # TODO: your code here
    raise NotImplementedError

    # 2. weight the cells and reduce
    weighted = per_cell * weight
    if reduction == "none":
        return weighted
    if reduction == "sum":
        return weighted.sum()
    # 3. the mean: divide by the right number
    # TODO: your code here
    raise NotImplementedError
