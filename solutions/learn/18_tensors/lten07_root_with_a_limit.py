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

# >>> HIDE
HINTS = [
    "Look at the formula of the slope: does it need x, or the root of x?",
    "`ctx.save_for_backward(root)` keeps the result. The first line of backward shows how it comes back.",
    "`root.clamp(min=ctx.floor)` is max(root, floor) for every cell. Do not forget to multiply by `grad`.",
    "forward has two inputs besides ctx, so backward returns two things. The second input is a Python number: None.",
]
# <<< HIDE


class LimitedSqrt(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, floor: float) -> torch.Tensor:
        ctx.floor = floor  # a Python number: a plain attribute is enough
        root = torch.sqrt(x)
        # 1. keep the one tensor that the way back needs
        # >>> SOLUTION
        ctx.save_for_backward(root)
        # <<< SOLUTION
        return root

    @staticmethod
    def backward(ctx, grad: torch.Tensor):
        (root,) = ctx.saved_tensors  # what forward kept, in the shape of x
        # 2. the gradient for x: what arrives, times the limited slope
        # >>> SOLUTION
        g_x = grad / (2 * root.clamp(min=ctx.floor))
        # <<< SOLUTION
        # 3. return one entry for every input of forward
        # >>> SOLUTION
        return g_x, None
        # <<< SOLUTION


def limited_sqrt(x: torch.Tensor, floor: float = 1e-3) -> torch.Tensor:
    return LimitedSqrt.apply(x, floor)


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time; one tensor of the size of x is kept.
# The twist is what to keep. The slope is written in terms of the result, so the result is kept and x is not. The same
#   holds for exp (slope: the result) and tanh (slope: 1 - result ** 2).
# Where the root is above the floor this is the true gradient, and gradcheck passes. Below it the gradient is wrong on
#   purpose, and gradcheck would fail there.
# Why v = 0 now gives 0: the way back through v ** 2 multiplies by 2 * v = 0. A finite number times 0 is 0; infinity
#   times 0 is nan.
# The usual alternative needs no Function: torch.sqrt(x + eps). It changes the value as well (sqrt(eps) at 0), which is
#   often acceptable. Clamping x before the root keeps the value nearly exact but gives slope 0 below the limit.
# <<< HIDE
