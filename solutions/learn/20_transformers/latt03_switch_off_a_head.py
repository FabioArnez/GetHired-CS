"""latt03 · Switch Off a Head  (easy · 8 min)

Lesson: Heads and masks (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
To find out what a head contributes, one switches it off and looks at what the model does without it. You are given
`joined`, of shape (time, dim): at every position the results of all heads, put side by side. With `heads` heads, each
result has dim / heads numbers: head 0 owns the first ones, head 1 the next ones, and so on.

`on`, of shape (heads,), is True for every head that keeps working. A head that is switched off no longer reacts to the
position: its result is replaced, at every position, by its average over all positions of the sequence. (Zeros would be a
value that the rest of the model may never have seen.)

Return a tensor of the shape of `joined`. Do not change `joined`.

Example
-------
    joined = [[1., 2., 10., 20.],          3 positions, dim 4
              [3., 4., 30., 40.],
              [5., 9., 80., 90.]]
    on     = [True, False]                 2 heads with 2 numbers each

    switch_off(joined, on)
        ->  [[1., 2., 40., 50.],           head 1 shows its average everywhere
             [3., 4., 40., 50.],
             [5., 9., 40., 50.]]

Constraints
-----------
dim is a multiple of the number of heads. Do not loop over heads or positions.

Aim for
-------
O(time * dim) time. Say the shape after every line, and why nothing has to be moved here.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "The last axis holds head 0, head 1, ... one after the other. Split it into two axes: which of them is the slow one "
    "and has to come first?",
    "`joined.reshape(time, heads, dim // heads)`: position, head, number within the head.",
    "`torch.where(condition, parts, average)` stretches all three. `parts` has shape (time, heads, head_dim) and `average` "
    "(heads, head_dim). Which shape must `on` have, so that it lies along the heads?",
    "`on[:, None]` has shape (heads, 1).",
]
# <<< HIDE


def switch_off(joined: torch.Tensor, on: torch.Tensor) -> torch.Tensor:
    time, dim = joined.shape
    heads = on.shape[0]
    # 1. give the heads an axis of their own: (time, heads, head_dim)
    # >>> SOLUTION
    parts = joined.reshape(time, heads, dim // heads)
    # <<< SOLUTION
    average = parts.mean(dim=0)  # (heads, head_dim): one vector per head
    # 2. keep the heads that are on, take the average for the others
    # >>> SOLUTION
    mixed = torch.where(on[:, None], parts, average)  # (heads, 1), (time, heads, head_dim), (heads, head_dim)
    # <<< SOLUTION
    # 3. merge heads and head_dim, which are still neighbours
    return mixed.reshape(time, dim)


# >>> HIDE
# Notes
# -----
# Complexity: O(time * dim) time and memory.
# The twist: `on` has to lie along the heads. Without the new axis, (heads,) meets head_dim: an error if the lengths
#   differ, and if they are equal, single numbers inside every head are switched off and no error appears.
# Nothing has to be moved, because every operation here works on one head at one position, or averages over positions. A
#   head axis in front of the time axis is needed only for the matrix products of the lookup itself.
# joined.reshape(heads, time, -1) has the same number of elements and hands head 0 the first positions.
# Replacing by the average is called mean ablation; zeros are zero ablation. If the model hardly changes, the head adds
#   little that depends on the position. Two heads that do the same job hide each other: switch both off to see it.
# <<< HIDE
