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

# >>> HIDE
HINTS = [
    "Demand 1: scale and shift must be 0 for every `cond`. Which starting values of the two linear layers do that?",
    "Demand 3: when `cond` is all zeros, what does a linear layer still add to its output? It would be trained too.",
    "Create both with `nn.Linear(cond_dim, conv.out_channels, bias=False)` and fill the weights with zeros "
    "(`nn.init.zeros_`). Freeze with `conv.requires_grad_(False)`; running it under no_grad would break demand 4.",
    "`scale` is (batch, channels) and the output of the convolution (batch, channels, frames). Aligned from the right they do "
    "not fit: give `scale` and `shift` a last axis of length 1 with `[:, :, None]`.",
]
# <<< HIDE


class SteeredConv(nn.Module):
    def __init__(self, conv: nn.Conv1d, cond_dim: int):
        super().__init__()
        # >>> SOLUTION
        self.conv = conv.requires_grad_(False)  # frozen, but gradients still pass through it to x
        # no bias: with cond = 0 there is nothing left that could move the output
        self.to_scale = nn.Linear(cond_dim, conv.out_channels, bias=False)
        self.to_shift = nn.Linear(cond_dim, conv.out_channels, bias=False)
        nn.init.zeros_(self.to_scale.weight)  # scale 0 and shift 0 for every cond: the old layer
        nn.init.zeros_(self.to_shift.weight)
        # <<< SOLUTION

    def forward(self, x: torch.Tensor, cond: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        y = self.conv(x)  # (batch, channels, frames)
        scale = self.to_scale(cond)[:, :, None]  # (batch, channels, 1): the same at every frame
        shift = self.to_shift(cond)[:, :, None]  # (batch, channels, 1)
        return y * (1 + scale) + shift
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist is demand 3. A bias that starts at zero passes demand 1 and is then trained away from zero, so the "unknown
#   machine" would drift. Without a bias, cond = 0 gives scale = shift = 0 whatever the weights have become. If you want the
#   unknown case to be trained as well, keep the bias: it is a choice, and it should be a conscious one.
# Zero weights are safe here: the gradient of to_shift.weight[c, k] is a sum of (gradient of the output) * cond[b, k], and
#   that of to_scale has conv(x) as one more factor. None of these is a trained number that starts at zero.
# `with torch.no_grad(): self.conv(x)` also keeps the filters fixed, but it cuts the path from the loss to x, and every layer
#   before this one stops learning. Freezing switches off the gradient of the parameters only.
# Shapes: (batch, channels) against (batch, channels, frames) is an error in most cases. When channels == frames and batch ==
#   channels or 1 it runs and scales the frames. Different lengths on every axis in your own tests make such bugs visible.
# Cost: O(batch * channels * cond_dim) for the dials and O(batch * channels * frames) to apply them, little next to the
#   convolution. Trained numbers: 2 * cond_dim * channels.
# Scaling and shifting features by a second input is known as feature-wise linear modulation (FiLM).
# Related: ar16 (the same kind of dials, with gates, in a transformer block), ar13 (a correction of the weights themselves).
# <<< HIDE
