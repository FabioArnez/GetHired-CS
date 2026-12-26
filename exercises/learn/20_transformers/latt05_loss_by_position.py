"""latt05 · A Loss for Every Position  (easy · 10 min)

Lesson: A block, and a stack of blocks (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
A model has read a batch of texts. `ids` holds their token ids, shape (batch, time), and `scores` holds the raw scores
the model gave, shape (batch, time, vocab): `scores[b, t]` was computed from the tokens 0 to t of text b, and it says
what the model expects as token t + 1.

Does the model get better when it has seen more of a text? Return one mean loss per position, shape (time - 1,): entry t
is the cross-entropy of the predictions made at position t, averaged over the texts.

The texts were filled up at the end with the token `pad`. A prediction whose right answer is a `pad` does not count,
neither in the sum nor in the number it is divided by. If no text has a real answer at some position, the entry is 0.

Examples
--------
    vocab = 4, pad = 0, all scores equal (so every loss is log(4) = 1.386):
    ids = [[1, 2, 3],
           [2, 1, 0]]        ->  [1.386, 1.386]     entry 1 is a mean over text 0 only

    ids = [[1, 0, 0]]        ->  [0., 0.]           nothing to predict but padding

Shapes
------
    scores (batch, time, vocab) float,  ids (batch, time) int64,  time >= 2  ->  (time - 1,)

Aim for
-------
No loop over texts or positions. Say the shape of every tensor.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def loss_by_position(scores: torch.Tensor, ids: torch.Tensor, pad: int) -> torch.Tensor:
    # 1. line up: `guess` (batch, time - 1, vocab) and the tokens that really came, `target` (batch, time - 1)
    # TODO: your code here
    raise NotImplementedError
    # 2. one loss per text and position; F.cross_entropy wants the classes on axis 1
    loss = F.cross_entropy(guess.transpose(1, 2), target, reduction="none")  # (batch, time - 1)
    # 3. for every position, the mean over the texts whose target is not `pad`
    # TODO: your code here
    raise NotImplementedError
