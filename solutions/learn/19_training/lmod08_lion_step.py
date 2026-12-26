"""lmod08 · One Step of Lion  (medium · 15 min)

Lesson: What an optimizer does with a gradient (learn/19_training)
Kind: write it yourself.

Problem
-------
Lion is an optimizer that keeps one running average per parameter and uses only the SIGN of its direction. Write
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

# >>> HIDE
HINTS = [
    "Changing a leaf tensor that requires grad in place is only allowed where autograd does not record: "
    "`with torch.no_grad():` around the loop.",
    "Two different mixtures of the same two tensors: one with beta1 for the direction, one with beta2 for the memory. "
    "The first needs the OLD memory, so work it out before you update `state[i]`.",
    "`torch.sign(x)` gives -1, 0 or 1 for each number.",
    "Weight decay is a factor for the parameter, `1 - lr * weight_decay`. Apply it before the move, so that it acts on the "
    "old value.",
]
# <<< HIDE


def lion_step(
    params: list[torch.Tensor],
    state: dict[int, torch.Tensor],
    lr: float,
    betas: tuple[float, float] = (0.9, 0.99),
    weight_decay: float = 0.0,
) -> None:
    # >>> SOLUTION
    beta1, beta2 = betas
    with torch.no_grad():  # the update is not part of the computation that autograd records
        for i, p in enumerate(params):
            g = p.grad
            if g is None:
                continue
            memory = state.get(i, torch.zeros_like(p))  # same shape as p
            direction = torch.sign(beta1 * memory + (1 - beta1) * g)  # -1, 0 or 1, from the old memory
            p *= 1 - lr * weight_decay  # decay first: it acts on the value before the step
            p -= lr * direction
            state[i] = beta2 * memory + (1 - beta2) * g  # a new tensor: neither g nor the old memory is changed
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time for n numbers, and n numbers of memory: half of what Adam keeps.
# The twist: the size of the gradient is thrown away completely. Dividing by the root of an average square makes steps of
#   ABOUT lr; the sign makes them exactly lr (or 0). So lr is the distance per step, for steep and flat directions alike,
#   and it is usually chosen several times smaller than for AdamW.
# There is no bias correction: at the start the memory is still small, so the new gradient decides most signs, and the
#   length of the step does not depend on the memory at all.
# A step of constant length never settles: near the lowest point the parameters jump to and fro by lr. A schedule that
#   falls at the end is part of the recipe.
# Mistakes the tests look for: updating the memory first and then mixing (the new gradient counts twice); adding the
#   weight decay to the gradient (it would vanish in the sign, or decide it); `p = p - ...` (the model never changes);
#   decaying a parameter that has no gradient.
# Clipping the gradient changes little here, because the size only matters through the memory's mixture of old and new.
# Source of the method: "Symbolic Discovery of Optimization Algorithms", Chen et al., 2023. It is not in torch.optim.
# <<< HIDE
