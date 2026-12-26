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

# >>> HIDE
HINTS = [
    "The gate is a weighted sum of the input of this moment, plus the bias, squeezed into the range from 0 to 1.",
    "`torch.sigmoid(x_t @ gate_weight + gate_bias)` has shape (batch, units), like `content` and `new`.",
    "If the share `write` is replaced, which share stays? The two shares add up to 1.",
    "`content = (1 - write) * content + write * new`, cell by cell.",
]
# <<< HIDE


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
        # >>> SOLUTION
        write = torch.sigmoid(x_t @ gate_weight + gate_bias)  # (batch, units)
        # <<< SOLUTION
        # 2. content: keep a part of the old number, add a part of the new one
        # >>> SOLUTION
        content = (1 - write) * content + write * new  # (batch, units)
        # <<< SOLUTION
        history.append(content)
    return torch.stack(history, dim=1)  # (batch, time, units)


# >>> HIDE
# Notes
# -----
# The twist: one gate does both jobs, so keep and write always add up to 1. The content is then a weighted average of the
#   start and of everything written, and it never leaves the range between the smallest and the largest of them. With two
#   separate gates the cell could also add without forgetting (keep 1, write 1), for example to count.
# With a fixed number in place of `write` this is a running average, as in the lesson on optimisers. The gate makes the rate
#   depend on the input: "take this one, ignore the next hundred".
# The gradient of the last content with respect to `start` is the product of all (1 - write), one factor per step. With the
#   gate shut it is 1 after any number of steps.
# `content` is given a new tensor in every round. An in-place `content *= ...` would change `start` for the caller, and
#   the tensors that `history` already holds.
# In larger cells the gates also look at what the cell holds at the moment. The gym exercise on the LSTM (ar17) has three
#   gates and a second state.
# <<< HIDE
