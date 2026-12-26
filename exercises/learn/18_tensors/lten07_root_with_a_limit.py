"""lten07 · A Square Root with a Limited Slope  (easy · 8 min)

Lesson: Write the backward pass yourself (learn/18_tensors)
Kind: complete the missing lines.

Problem
-------
The slope of sqrt(x) is 1 / (2 * sqrt(x)). At x = 0 it is infinite, and infinity times 0 is nan: that is what PyTorch
gives for the length of a vector of zeros, torch.sqrt((v ** 2).sum()).

Write `LimitedSqrt`, a square root with these two properties:

  * the value is exact: forward returns sqrt(x), also at 0;
  * the slope has a limit: backward uses 1 / (2 * max(sqrt(x), floor)) for every cell. `floor` is a Python number
    above 0, so the slope is never larger than 1 / (2 * floor).

The wrapper `limited_sqrt(x, floor)` is given.

Examples
--------
    x = [4, 0.25, 0],  floor = 0.25
    limited_sqrt(x, 0.25)  ->  [2, 0.5, 0]
    its slopes             ->  [0.25, 1, 2]       (at 0: 1 / (2 * 0.25))

    v = [0, 0, 0]:  the gradient of limited_sqrt((v ** 2).sum(), 0.25) with respect to v  ->  [0, 0, 0], no nan

Shapes
------
x of any shape, no negative numbers  ->  the same shape

Aim for
-------
Keep one tensor for the way back, and compute the root only once.
"""

from __future__ import annotations

import torch


class LimitedSqrt(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, floor: float) -> torch.Tensor:
        ctx.floor = floor  # a Python number: a plain attribute is enough
        root = torch.sqrt(x)
        # 1. keep the one tensor that the way back needs
        # TODO: your code here
        raise NotImplementedError
        return root

    @staticmethod
    def backward(ctx, grad: torch.Tensor):
        (root,) = ctx.saved_tensors  # what forward kept, in the shape of x
        # 2. the gradient for x: what arrives, times the limited slope
        # TODO: your code here
        raise NotImplementedError
        # 3. return one entry for every input of forward
        # TODO: your code here
        raise NotImplementedError


def limited_sqrt(x: torch.Tensor, floor: float = 1e-3) -> torch.Tensor:
    return LimitedSqrt.apply(x, floor)
