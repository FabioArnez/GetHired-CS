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

# >>> HIDE
HINTS = [
    "Make two leaves from the two start numbers, with `dtype=t.dtype` and `requires_grad=True`. Everything else is a loop.",
    "One round: compute the loss, store `loss.item()`, call `loss.backward()`, update both leaves, clear both `.grad`.",
    "`loss.backward()` once is enough: it fills `.grad` of both leaves, for the values from before the step.",
    "Update in place inside `with torch.no_grad():`, for example `for p in (a, b): p -= lr * p.grad`, then "
    "`p.grad = None`. A new name for a new tensor would lose the leaf.",
]
# <<< HIDE


def fit_decay(
    t: torch.Tensor, y: torch.Tensor, a: float, b: float, lr: float, steps: int
) -> tuple[float, float, list[float]]:
    # >>> SOLUTION
    height = torch.tensor(a, dtype=t.dtype, requires_grad=True)  # ()
    rate = torch.tensor(b, dtype=t.dtype, requires_grad=True)  # ()
    losses = []
    for _ in range(steps):
        pred = height * torch.exp(-rate * t)  # (n,)
        loss = ((pred - y) ** 2).mean()  # ()
        losses.append(loss.item())  # a plain number: the list keeps no record alive
        loss.backward()  # one walk fills both .grad
        with torch.no_grad():
            for p in (height, rate):
                p -= lr * p.grad  # in place: p stays the same leaf
                p.grad = None  # backward() adds, so start the next round empty
    return height.item(), rate.item(), losses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(steps * n) time, O(n) memory: the record of a round is gone when the next loss gets its name.
# By hand: the gradient for a is mean(2 * error * exp(-b * t)), the one for b is mean(-2 * error * a * t * exp(-b * t)).
# Common mistakes:
#   two losses or two calls of backward(), with a updated in between: b then uses the new a;
#   losses.append(loss): a list of tensors, each of which holds on to the record of its round;
#   p = p - lr * p.grad in the loop over (height, rate): that only moves the name p, and the leaves never change.
# For exact data the fit could be found from a straight line through log(y). With noise that weighs the small values too
#   heavily, and log fails for a measured value of 0 or less, as in the example.
# torch.optim.SGD does the same update; writing it once by hand shows that an optimiser is a loop over leaves.
# <<< HIDE
