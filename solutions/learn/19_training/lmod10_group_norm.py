"""lmod10 · Normalise in Groups of Channels  (medium · 15 min)

Lesson: Losses and normalisation from the formula (learn/19_training)
Kind: write it yourself.

Problem
-------
`x` has shape (batch, channels, length). Group normalisation splits the channels of every example into `groups` groups
of neighbouring channels, all of the same size: with 6 channels and 2 groups, channels 0, 1, 2 form one group and
channels 3, 4, 5 the other. All cells of one example that belong to the same group, over all its channels and all
positions, share one mean and one variance:

    y = (x - mean) / sqrt(variance + eps)

The variance divides by the number of cells in the group (not by that number minus 1). There is no learned scale and
no learned shift.

Return a tensor of the shape of `x`. Do not change `x`.

Do not call torch.nn.functional.group_norm or another ready-made normalisation; the tests compare with it.

Examples
--------
    x = [[[1., 3.], [5., 7.], [0., 0.], [2., 2.]]]          shape (1, 4, 2)

    group_norm(x, 2)  ->  [[[-1.342, -0.447], [0.447, 1.342], [-1., -1.], [1., 1.]]]
        (group 0 holds 1, 3, 5, 7: mean 4, variance 5;  group 1 holds 0, 0, 2, 2: mean 1, variance 1)

Shapes
------
    x (batch, channels, length) float  ->  (batch, channels, length)
    channels is a multiple of groups. x may be a transposed tensor, whose numbers do not lie in memory in reading order.

Aim for
-------
No Python loop. Before the first line, say how many means there are.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "How many means are there? One per example and per group: batch * groups.",
    "Give the groups an axis of their own. Neighbouring channels form a group, so the axis of the channels can be split "
    "in two: (batch, groups, channels // groups, length).",
    "Reduce over the last two axes and keep them, so that the statistics have shape (batch, groups, 1, 1) and stretch "
    "over the cells they were made from.",
    "`var(dim=(2, 3), keepdim=True, correction=0)` divides by the number of cells. Put eps inside the square root, and "
    "end with a reshape to `x.shape`.",
]
# <<< HIDE


def group_norm(x: torch.Tensor, groups: int, eps: float = 1e-5) -> torch.Tensor:
    # >>> SOLUTION
    batch, channels, length = x.shape
    g = x.reshape(batch, groups, channels // groups, length)  # reshape, not view: x may be transposed
    mean = g.mean(dim=(2, 3), keepdim=True)  # (batch, groups, 1, 1)
    var = g.var(dim=(2, 3), keepdim=True, correction=0)  # (batch, groups, 1, 1), divides by the number of cells
    y = (g - mean) / torch.sqrt(var + eps)  # (batch, groups, channels // groups, length)
    return y.reshape(x.shape)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(number of cells) time and memory.
# groups=1 takes one mean per example over channels and positions together. groups=channels takes one mean per example
#   and channel, which is called instance normalisation. Everything between is a compromise between the two.
# No mean runs over the batch, so an example is treated in the same way alone, in a batch of 2 or in a batch of 256. That
#   is why group normalisation replaces batch normalisation where memory allows only a few large images per batch.
# The library version adds one learned scale and one learned shift per CHANNEL (not per group), shape (channels,).
# Pitfalls: torch's var divides by n - 1 unless correction=0; eps belongs inside the square root; splitting the channels
#   as (batch, channels // groups, groups, length) has a legal shape and puts channels 0, 2, 4 into one group.
# If the group has a single cell (one channel per group and length 1), x - mean is 0 and so is the whole output.
# Related: pt13 (layer norm, RMS norm and batch norm as modules), np14 (batch norm and its backward pass).
# <<< HIDE
