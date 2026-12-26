"""lgen03 · A Memory with One Gate  (easy · 10 min)

Lesson: Gates: remembering and routing (learn/21_model_families)
Kind: complete the missing lines.

Problem
-------
A memory holds a few numbers, its units. At every time step the input proposes new numbers, and one gate per unit decides
how much of the old number is replaced:

    write   = sigmoid(x_t @ gate_weight + gate_bias)          between 0 and 1, one per example and unit
    new     = x_t @ new_weight                                what would be written
    content = (the part that is kept) + (the part that is written)

A gate of 1 replaces the number by the new one, a gate of 0 leaves it as it is, and a gate of 0.25 keeps three quarters of
the old number and adds a quarter of the new one.

`x` has shape (batch, time, features), `start` has shape (batch, units) and is the content before the first step. Return the
content after every step, shape (batch, time, units).

Examples
--------
One example, 3 steps, 2 features, 1 unit. The first feature is the value, the second one opens the gate:

    x           = [[[7.0, 1.0], [5.0, 0.0], [3.0, 1.0]]]
    gate_weight = [[0.0], [60.0]],  gate_bias = [-30.0],  new_weight = [[1.0], [0.0]],  start = [[2.0]]

    run_memory(x, start, gate_weight, gate_bias, new_weight)  ->  [[[7.0], [7.0], [3.0]]]
        the gates are 1, 0, 1 (up to a tiny rest): 7 is written, 5 is ignored, 3 is written

Shapes
------
    x[:, t] (batch, features) @ gate_weight (features, units) + gate_bias (units,)  ->  (batch, units)

Aim for
-------
One loop over the time steps and no other loop. No in-place changes, so that gradients can flow back to `start`.
"""

from __future__ import annotations

import torch


def run_memory(
    x: torch.Tensor,
    start: torch.Tensor,
    gate_weight: torch.Tensor,
    gate_bias: torch.Tensor,
    new_weight: torch.Tensor,
) -> torch.Tensor:
    content = start  # (batch, units)
    history = []
    for t in range(x.shape[1]):
        x_t = x[:, t]  # (batch, features)
        new = x_t @ new_weight  # (batch, units)
        # 1. write: one gate per example and unit, computed from the input of this step
        # TODO: your code here
        raise NotImplementedError
        # 2. content: keep a part of the old number, add a part of the new one
        # TODO: your code here
        raise NotImplementedError
        history.append(content)
    return torch.stack(history, dim=1)  # (batch, time, units)
