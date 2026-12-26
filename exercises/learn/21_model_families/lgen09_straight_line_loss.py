"""lgen09 · A Loss on the Straight Line  (easy · 10 min)

Lesson: Learning to remove noise (learn/21_model_families)
Kind: complete the missing lines.

Problem
-------
Pictures are mixed with noise along a straight line. For a picture and its noise, and a time t between 0 and 1,

    mixed = (1 - t) * picture + t * noise

At t = 0 this is the picture, at t = 1 it is the noise. When t grows, the mixture moves at a constant speed. That speed,
one number for every pixel, is the `direction`, and it is what the network is asked for.

A batch holds pictures at different times: `t` has one number per picture. `model(mixed, t)` returns a tensor in the
shape of `mixed`, and it wants the times in the shape (batch,).

Return one loss for each picture: the mean, over all of its numbers, of the squared difference between the answer of the
model and the direction.

Examples
--------
    picture = [[2., 0.], [2., 0.]], noise = [[-1., 1.], [-1., 1.]], t = [0.5, 0.]

    mixed                                    [[0.5, 0.5], [2., 0.]]
    direction                                [[-3., 1.], [-3., 1.]]
    a model that always answers 0 has the    loss [5., 5.]           ((9 + 1) / 2 for each picture)

Shapes
------
    picture, noise (batch, ...) with any number of further axes, for example (batch, channels, height, width)
    t (batch,)  ->  (batch,)

Aim for
-------
No Python loop over the batch. Beware of a batch size that happens to equal the width of the pictures.
"""

from __future__ import annotations

from typing import Callable

import torch


def line_loss(
    model: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    picture: torch.Tensor,
    noise: torch.Tensor,
    t: torch.Tensor,
) -> torch.Tensor:
    # 1. the times, in a shape that stretches over the pictures. Keep `t` as it is: the model needs it.
    # TODO: your code here
    raise NotImplementedError

    # 2. the mixture of every picture at its own time, and the direction in which it moves when t grows
    # TODO: your code here
    raise NotImplementedError

    # 3. ask the model, and compare: one mean per picture
    off = model(mixed, t) - direction  # (batch, ...)
    return (off**2).flatten(start_dim=1).mean(dim=1)  # (batch,)
