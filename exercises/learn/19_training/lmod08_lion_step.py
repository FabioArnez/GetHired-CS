"""lmod08 · One Step of Lion  (medium · 15 min)

Lesson: What an optimiser does with a gradient (learn/19_training)
Kind: write it yourself.

Problem
-------
Lion is an optimiser that keeps one running average per parameter and uses only the SIGN of its direction. Write
`lion_step(params, state, lr, betas=(0.9, 0.99), weight_decay=0.0)`. It performs one step and returns None.

`params` is a list of leaf tensors that require grad; the gradient of each is in its `.grad`. `state` is a dict that belongs
to the caller and is empty before the first step. For parameter i, `state[i]` is its memory: a running average of its
gradients, with the shape of the parameter, starting at zeros. With `beta1, beta2 = betas`:

  * The direction is the sign (-1, 0 or 1) of a mixture: beta1 parts of the memory as it was before this step, and
    1 - beta1 parts of the new gradient. Every number of the parameter moves by `lr` against its direction.
  * Weight decay works directly on the parameter, not through the gradient: in the same step each number also loses the
    fraction `lr * weight_decay` of the value it had before the step.
  * The memory then takes in the new gradient: beta2 parts of the old memory, 1 - beta2 parts of the gradient.
  * A parameter whose `.grad` is None is left alone: no move, no weight decay, no memory.

The parameters are changed in place: they stay the same tensors, still require grad, and their `.grad` keeps its values.

Examples
--------
    p = [1.0, -2.0, 4.0] with p.grad = [0.3, -50.0, 0.0], lr = 0.1
        ->  p = [0.9, -1.9, 4.0],  state[0] = [0.003, -0.5, 0.0]
    the same with weight_decay = 0.5
        ->  p = [0.85, -1.8, 3.8]

    betas = (0.5, 0.5), lr = 0.1, p = [1.0]; first p.grad = [4.0], then p.grad = [-1.0]
        ->  p = [0.9], then p = [0.8]      (the second gradient points the other way, but the memory outvotes it)

Shapes
------
Parameters may have any shapes, and each may have a different one.

Aim for
-------
One loop over the parameters, no loop over their numbers. One remembered number per number of the model.
"""

from __future__ import annotations

import torch


def lion_step(
    params: list[torch.Tensor],
    state: dict[int, torch.Tensor],
    lr: float,
    betas: tuple[float, float] = (0.9, 0.99),
    weight_decay: float = 0.0,
) -> None:
    # TODO: your code here
    raise NotImplementedError
