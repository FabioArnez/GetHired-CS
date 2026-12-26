"""lten08 · A Clamp That Lets You Back In  (medium · 15 min)

Lesson: Write the backward pass yourself (learn/18_tensors)
Kind: write it yourself.

Problem
-------
torch.clamp(x, lo, hi) has slope 0 outside the range. A parameter that has got outside receives the gradient 0 and never
moves again, even if the loss would like to pull it back.

Write `ReturningClamp`, a torch.autograd.Function with the values of a clamp and a kinder way back:

  * forward(ctx, x, lo, hi) returns x with every cell below lo set to lo and every cell above hi set to hi;
  * backward(ctx, grad) decides for every cell. A step of gradient descent moves x against its gradient, so x goes down
    when the gradient is positive and up when it is negative. Pass the incoming gradient on unchanged
        - where lo <= x <= hi, the two ends included,
        - and where x is outside, if a step against the gradient moves x towards the range.
    In all other cells return 0.

`lo` and `hi` are Python numbers with lo < hi. The wrapper `returning_clamp(x, lo, hi)` is given.

Examples
--------
    lo = 0,  hi = 1
    x                   =  [-2, -2, 0.5,  3,  3]
    value               =  [ 0,  0, 0.5,  1,  1]
    incoming gradient   =  [ 4, -4,   4,  4, -4]
    gradient for x      =  [ 0, -4,   4,  4,  0]

Shapes
------
x of any shape  ->  the same shape

Aim for
-------
No Python loop. Do not change `x` or the incoming gradient in place.
"""

from __future__ import annotations

import torch


class ReturningClamp(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, lo: float, hi: float) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad: torch.Tensor):
        # TODO: your code here
        raise NotImplementedError


def returning_clamp(x: torch.Tensor, lo: float, hi: float) -> torch.Tensor:
    return ReturningClamp.apply(x, lo, hi)
