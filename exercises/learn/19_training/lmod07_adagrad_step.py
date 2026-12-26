"""lmod07 · One Step of Adagrad  (easy · 8 min)

Lesson: What an optimiser does with a gradient (learn/19_training)
Kind: complete the missing lines.

Problem
-------
Adagrad gives every single number of a parameter a step size of its own. For each number it remembers the SUM of all
squared gradients so far, and it divides the step by the root of that sum.

`adagrad_step(params, grads, state, lr, eps=1e-10)` performs one step and returns None:

  * `params` is a list of tensors (plain ones, autograd is not involved). They are changed in place.
  * `grads` is a list of the same length. `grads[i]` has the shape of `params[i]`, or it is None: then parameter i is
    skipped. Gradients are not changed.
  * `state` is a dict that belongs to the caller and is empty before the first step. `state[i]` is the sum of squared
    gradients of parameter i, a tensor of the same shape. Update it, because the next call needs it.
  * The new gradient is added to the sum first. Then every number moves by `lr` times its gradient, divided by the root of
    its sum plus `eps`, against the gradient.

Examples
--------
    p = torch.tensor([1.0, 1.0]);  state = {}
    adagrad_step([p], [torch.tensor([3.0, -4.0])], state, lr=0.5)   ->  p = [0.5, 1.5],  state[0] = [9, 16]
    adagrad_step([p], [torch.tensor([4.0,  3.0])], state, lr=0.5)   ->  p = [0.1, 1.2],  state[0] = [25, 25]

Shapes
------
Parameters may have any shapes, and each may have a different one.

Aim for
-------
No loop over the numbers of a tensor. O(n) time, and n extra numbers to remember.
"""

from __future__ import annotations

import torch


def adagrad_step(
    params: list[torch.Tensor],
    grads: list[torch.Tensor | None],
    state: dict[int, torch.Tensor],
    lr: float,
    eps: float = 1e-10,
) -> None:
    for i, (p, g) in enumerate(zip(params, grads)):
        if g is None:
            continue
        if i not in state:
            state[i] = torch.zeros_like(p)  # the first gradient of this parameter: nothing added up yet
        total = state[i]  # same shape as p
        # 1. remember: the squared gradient joins the sum that is kept in `state`
        # TODO: your code here
        raise NotImplementedError
        # 2. step: against the gradient, divided by the root of the sum
        # TODO: your code here
        raise NotImplementedError
