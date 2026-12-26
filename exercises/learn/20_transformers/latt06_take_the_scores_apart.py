"""latt06 · Take the Scores Apart  (medium · 15 min)

Lesson: A block, and a stack of blocks (learn/20_transformers)
Kind: write it yourself.

Problem
-------
A small model works like this. Its input `x` has shape (time, dim). Each function in `parts` takes a tensor of shape
(time, dim), returns one of the same shape, and is wired with a residual path: it reads the stream as it stands at that
moment, and what it returns is added to the stream. `parts` is applied in order.

At the end, the vector of every position is divided by its own length (the root of the sum of its squares). Then the matrix
`readout`, shape (dim, vocab), turns it into scores: score = vector @ readout.

The final stream is a sum of len(parts) + 1 pieces: the input, and what each part added. So the scores are a sum of
len(parts) + 1 pieces as well. Return these pieces, shape (len(parts) + 1, time, vocab): entry 0 comes from the input `x`,
entry i from the i-th part. Added up along axis 0, they must give the model's scores.

Examples
--------
    x = [[3., 0.]],  readout = [[1., 0., 2.],
                                [0., 1., 1.]],  one part that always returns [[0., 4.]]

    final stream [3, 4], length 5, scores [0.6, 0.8, 2.0]
    ->  [[[0.6, 0.0, 1.2]],       from the input:  [3, 0] / 5
         [[0.0, 0.8, 0.8]]]       from the part:   [0, 4] / 5

    no parts at all  ->  shape (1, time, vocab), the scores themselves

Constraints
-----------
The final vector of a position is never all zeros. Call every part exactly once, and do not change `x`.

Aim for
-------
One loop over the parts, no loop over positions or tokens. Before you start, answer this: the pieces are not divided by
their own lengths. By which number, then?
"""

from __future__ import annotations

from typing import Callable

import torch


def score_pieces(
    x: torch.Tensor, parts: list[Callable[[torch.Tensor], torch.Tensor]], readout: torch.Tensor
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
