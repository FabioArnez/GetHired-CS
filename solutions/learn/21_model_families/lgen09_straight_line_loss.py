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

# >>> HIDE
HINTS = [
    "Shapes are aligned from the right, so (batch,) would meet the last axis of the pictures. Which shape stretches over "
    "all the axes behind the batch?",
    "With four axes it is (batch, 1, 1, 1). In general: one axis of length batch and `picture.ndim - 1` axes of length 1. "
    "`t.reshape(-1, *[1] * k)` makes k of them.",
    "The direction: by how much does (1 - t) * picture + t * noise change when t goes from 0 to 1?",
    "stretched = t.reshape(-1, *[1] * (picture.ndim - 1)); then the mixture as in the formula; "
    "direction = noise - picture.",
]
# <<< HIDE


def line_loss(
    model: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    picture: torch.Tensor,
    noise: torch.Tensor,
    t: torch.Tensor,
) -> torch.Tensor:
    # 1. the times, in a shape that stretches over the pictures. Keep `t` as it is: the model needs it.
    # >>> SOLUTION
    stretched = t.reshape(-1, *[1] * (picture.ndim - 1))  # (batch, 1, ..., 1)
    # <<< SOLUTION

    # 2. the mixture of every picture at its own time, and the direction in which it moves when t grows
    # >>> SOLUTION
    mixed = (1 - stretched) * picture + stretched * noise  # (batch, ...)
    direction = noise - picture  # (batch, ...): the slope of `mixed` in t, the same at every time
    # <<< SOLUTION

    # 3. ask the model, and compare: one mean per picture
    off = model(mixed, t) - direction  # (batch, ...)
    return (off**2).flatten(start_dim=1).mean(dim=1)  # (batch,)


# >>> HIDE
# Notes
# -----
# Complexity: O(size of the batch), plus one pass through the network.
# The direction does not depend on t. What the network has to guess still does: it sees only the mixture, and at every
#   time another set of (picture, noise) pairs could lie behind the same mixture. Under squared error it learns their
#   average direction.
# From a guessed direction d, both ends of the line follow without any division: picture = mixed - t * d and
#   noise = mixed + (1 - t) * d. With a guess of the noise one would have to divide by 1 - t, which is 0 at the start.
# One loss per picture and not one per batch: it can be plotted against t (the ends are the hard part), or weighted by t,
#   before it is averaged.
# Pitfalls: (1 - t) * picture with t of shape (batch,) is an error for most shapes and silently wrong when the batch is
#   as large as the last axis; overwriting `t` with the stretched version hands the model a shape that it does not
#   expect; the direction with the wrong sign trains well and walks the wrong way.
# Related: ar15 (the mixture whose squared factors add up to 1, with the noise as the target).
# <<< HIDE
