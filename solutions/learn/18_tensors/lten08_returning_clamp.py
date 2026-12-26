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

# >>> HIDE
HINTS = [
    "backward has to know, for every cell, whether x was below, inside or above. What do you keep in forward for that? "
    "The two bounds are plain numbers and can be attributes of ctx.",
    "x above hi has to go down. A step goes against the gradient, so that is the case where grad > 0. Below lo it is the "
    "other way round.",
    "Write it as one mask: `passes = inside | (above & (grad > 0)) | (below & (grad < 0))`.",
    "Return `grad * passes` (or `torch.where(passes, grad, 0)`), and None for each of the two bounds.",
]
# <<< HIDE


class ReturningClamp(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, lo: float, hi: float) -> torch.Tensor:
        # >>> SOLUTION
        ctx.save_for_backward(x)
        ctx.lo, ctx.hi = lo, hi
        return x.clamp(lo, hi)
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad: torch.Tensor):
        # >>> SOLUTION
        (x,) = ctx.saved_tensors
        inside = (x >= ctx.lo) & (x <= ctx.hi)
        back_down = (x > ctx.hi) & (grad > 0)  # a step against a positive gradient lowers x
        back_up = (x < ctx.lo) & (grad < 0)  # a step against a negative gradient raises x
        passes = inside | back_down | back_up
        return grad * passes, None, None  # one entry per input; the bounds have no gradient
        # <<< SOLUTION


def returning_clamp(x: torch.Tensor, lo: float, hi: float) -> torch.Tensor:
    return ReturningClamp.apply(x, lo, hi)


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time; one tensor of the size of x is kept.
# The twist: the answer depends on the SIGN of the incoming gradient, not only on x. No derivative does that: for -grad a
#   true vector-Jacobian product returns the opposite of what it returns for grad. So no arrangement of ordinary
#   operations and detach() gives this rule; it needs a Function (or a hook on the tensor).
# gradcheck passes for x strictly inside the range and must fail outside, where the true slope is 0. Test the rule itself:
#   hand in a gradient with y.backward(v) and compare with the description.
# The sign convention is the usual one, descent. A program that climbs (adds the gradient) would need the rule reversed.
# Common mistakes: reversing the sign, x > hi together with grad < 0, which lets values run further away; returning one
#   entry in place of three; and zeroing cells of `grad` in place, which other steps of the walk may still need.
# Learned bounds, such as a scale that must stay positive, are a typical use.
# <<< HIDE
