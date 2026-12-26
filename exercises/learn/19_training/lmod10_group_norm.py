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


def group_norm(x: torch.Tensor, groups: int, eps: float = 1e-5) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
