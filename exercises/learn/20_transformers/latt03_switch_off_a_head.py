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


def switch_off(joined: torch.Tensor, on: torch.Tensor) -> torch.Tensor:
    time, dim = joined.shape
    heads = on.shape[0]
    # 1. give the heads an axis of their own: (time, heads, head_dim)
    # TODO: your code here
    raise NotImplementedError
    average = parts.mean(dim=0)  # (heads, head_dim): one vector per head
    # 2. keep the heads that are on, take the average for the others
    # TODO: your code here
    raise NotImplementedError
    # 3. merge heads and head_dim, which are still neighbours
    return mixed.reshape(time, dim)
