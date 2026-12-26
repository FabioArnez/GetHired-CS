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

# >>> HIDE
HINTS = [
    "Split the task: first find for every row the NUMBER of its last real position, then pick one vector per row.",
    "The last real position is the largest one. So this is a maximum over the real positions: replace the padded ones "
    "by a number that can never win. Which number is below every position and also tells you that a row is empty?",
    "`torch.where(mask, torch.arange(time), -1).amax(dim=1)` has shape (batch,) and holds -1 for an empty row.",
    "One pick per row: `h[torch.arange(batch), last]`, shape (batch, dim). Then `torch.where` with a condition of shape "
    "(batch, 1) puts `empty` where `last` is -1.",
]
# <<< HIDE


def last_real(h: torch.Tensor, mask: torch.Tensor, empty: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    batch, time, _ = h.shape
    position = torch.arange(time, device=h.device)  # (time,)
    last = torch.where(mask, position, -1).amax(dim=1)  # (batch,): -1 where nothing is real
    picked = h[torch.arange(batch, device=h.device), last]  # (batch, dim): one position per row
    return torch.where((last >= 0)[:, None], picked, empty)  # (batch, 1) against (batch, dim) and (dim,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * time) to find the positions, O(batch * dim) to pick the vectors.
# The twist: a row without real positions. Its "last position" is -1, and h[i, -1] is a legal index: it picks the last
#   column, which is padding. No error appears, so the empty rows have to be replaced afterwards.
# With padding on the right and no empty rows, mask.sum(dim=1) - 1 is the same position. With padding on the left it is
#   wrong, and there h[:, -1] is right. Going by the mask works for both.
# gather does the pick too: the index must have shape (batch, 1, dim), last[:, None, None].expand(-1, 1, dim), and it
#   refuses -1, so clamp the index first.
# Follow-up: "why not the mean over the real positions?" Both are used. The last position is natural for a model that
#   reads from left to right, because only its last output has seen the whole sequence.
# Related: pt08 (padding and masks), pt03 (gather), ar09 (generation, where padding stands on the left).
# <<< HIDE
