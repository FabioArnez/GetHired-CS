"""lmod06 · The Last Real Vector of Every Sequence  (medium · 15 min)

Lesson: Batches of things of unequal length (learn/19_training)
Kind: write it yourself.

Problem
-------
A model has read a padded batch and returned one vector per position: `h` of shape (batch, time, dim). `mask` of shape
(batch, time) is True where a position is real and False where it is padding. To classify a sequence, you want the
vector at its last real position.

The padding may stand on the right, on the left, or on both sides, so go by the mask and not by a count. A sequence
may also have no real position at all: its result is the vector `empty`, of shape (dim,).

Return a tensor of shape (batch, dim) with the dtype of `h`. Do not change `h` or `mask`.

Examples
--------
    h = [[[1., 10.], [2., 20.], [3., 30.]],
         [[4., 40.], [5., 50.], [6., 60.]],
         [[7., 70.], [8., 80.], [9., 90.]]]
    mask = [[True, True, False],       last real position: 1
            [False, True, True],       last real position: 2
            [False, False, False]]     none
    empty = [0., -1.]

    last_real(h, mask, empty)   ->  [[2., 20.], [6., 60.], [0., -1.]]

Shapes
------
    h (batch, time, dim) float;  mask (batch, time) bool;  empty (dim,) float
    batch, time and dim are at least 1

Aim for
-------
No Python loop. Say the shape of every intermediate result.
"""

from __future__ import annotations

import torch


def last_real(h: torch.Tensor, mask: torch.Tensor, empty: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
