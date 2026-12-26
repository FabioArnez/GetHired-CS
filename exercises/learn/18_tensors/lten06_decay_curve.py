"""lten06 · Fit a Decay Curve  (easy · 15 min)

Lesson: What autograd records (learn/18_tensors)
Kind: write it yourself.

Problem
-------
A quantity was measured as y[i] at the times t[i], and it is expected to fade away like

    model(t) = a * exp(-b * t)

Find `a` and `b` by gradient descent. The loss is the mean over i of (model(t[i]) - y[i]) ** 2. Start from the given
numbers `a` and `b` and take `steps` steps with the step size `lr`. In every step both numbers move against their
gradients, and both gradients are taken at the values from before the step.

Return three things: the last a and the last b as Python floats, and a list with the loss before each step, also as
Python floats (so the list has `steps` entries).

Examples
--------
    t = [0, 1],  y = [2, 0]
    fit_decay(t, y, a=1, b=0, lr=0.5, steps=1)    ->  (1.0, 0.5, [1.0])
        both predictions are 1, the errors are [-1, 1], the gradients are 0 for a and -1 for b
    fit_decay(t, y, a=1, b=0, lr=0.5, steps=0)    ->  (1.0, 0.0, [])

Shapes
------
t, y (n,), floating point  ->  float, float, list of `steps` floats

Constraints
-----------
Do not change `t` and `y`. Do the arithmetic in the dtype of `t`.

Aim for
-------
`backward()`, without a class from torch.optim and without working out a gradient by hand. No record may outlive its
round.
"""

from __future__ import annotations

import torch


def fit_decay(
    t: torch.Tensor, y: torch.Tensor, a: float, b: float, lr: float, steps: int
) -> tuple[float, float, list[float]]:
    # TODO: your code here
    raise NotImplementedError
