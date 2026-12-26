"""lgen06 · A Convolution with a Second Input  (medium · 15 min)

Lesson: Change a big model a little (learn/21_model_families)
Kind: write it yourself.

Problem
-------
`conv` is a trained `nn.Conv1d`: a set of filters that slides along a signal and turns (batch, inputs, time) into
(batch, channels, frames). The signals now come from several machines, and which filters matter depends on the machine. Write
`SteeredConv(conv, cond_dim)`, a module that keeps `conv` as it is and adds a second input `cond`, shape (batch, cond_dim),
which describes the machine of each example:

    out[b, c, t]  =  conv(x)[b, c, t] * (1 + scale[b, c]) + shift[b, c]

`scale[b]` and `shift[b]` hold one number per channel. Each is a weighted sum of the numbers in `cond[b]`.

Attributes (the tests use these names):

  * `conv`: the given layer, frozen;
  * `to_scale` and `to_shift`: two `nn.Linear` layers that compute `scale` and `shift` from `cond`.

What must hold:

  1. A new SteeredConv returns exactly `conv(x)`, for every `x` and every `cond`.
  2. Training changes `to_scale` and `to_shift` and nothing else, and both receive a gradient from the first step on.
  3. A `cond` of zeros means "unknown machine". Its output is exactly `conv(x)`, also AFTER any amount of training.
  4. The layer may stand in the middle of a model: `x` must still receive its gradient.

Examples
--------
    conv = nn.Conv1d(3, 4, kernel_size=2)
    layer = SteeredConv(conv, cond_dim=5)
    layer(torch.randn(2, 3, 9), torch.randn(2, 5))      ->  shape (2, 4, 8), equal to conv of the first input
    numbers that are trained: 2 * 5 * 4 = 40

Shapes
------
    x (batch, inputs, time), cond (batch, cond_dim)  ->  (batch, channels, frames)
    The number of channels is `conv.out_channels`.

Aim for
-------
No Python loop. Before you multiply, write the two shapes under each other.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class SteeredConv(nn.Module):
    def __init__(self, conv: nn.Conv1d, cond_dim: int):
        super().__init__()
        # TODO: your code here
        raise NotImplementedError

    def forward(self, x: torch.Tensor, cond: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
