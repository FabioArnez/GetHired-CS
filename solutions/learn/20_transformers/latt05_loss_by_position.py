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

# >>> HIDE
HINTS = [
    "Which scores have no right answer in `ids`? And which token is never the answer to anything?",
    "Drop the last position of `scores` and the first token of `ids`. Both then have time - 1 positions, and entry t of "
    "one belongs to entry t of the other.",
    "A mean that ignores cells: multiply the losses by a mask, add up along the batch axis, and divide by the sum of the "
    "mask along the same axis.",
    "`real = target != pad` is the mask. Where a column of it is all False, divide by 1: `.clamp(min=1)`.",
]
# <<< HIDE


def loss_by_position(scores: torch.Tensor, ids: torch.Tensor, pad: int) -> torch.Tensor:
    # 1. line up: `guess` (batch, time - 1, vocab) and the tokens that really came, `target` (batch, time - 1)
    # >>> SOLUTION
    guess = scores[:, :-1]  # the last position predicts a token that is not in ids
    target = ids[:, 1:]  # the first token is never predicted
    # <<< SOLUTION
    # 2. one loss per text and position; F.cross_entropy wants the classes on axis 1
    loss = F.cross_entropy(guess.transpose(1, 2), target, reduction="none")  # (batch, time - 1)
    # 3. for every position, the mean over the texts whose target is not `pad`
    # >>> SOLUTION
    real = target != pad  # (batch, time - 1), True where there is something to predict
    return (loss * real).sum(dim=0) / real.sum(dim=0).clamp(min=1)  # (time - 1,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * time * vocab), all of it in the cross-entropy.
# The classic mistakes: no shift at all (the model is then asked for the token it has just read), and a shift the wrong way
#   round (scores[:, 1:] with ids[:, :-1]), which asks for the token before. All of them run without an error.
# Shift once, in one place. If the data loader already returns inputs and targets that are shifted, do not do it again.
# The mask is made from the TARGET, not from the input: the last real token of a text is a fine input, but its right
#   answer is a pad.
# Dividing by the batch size instead of real.sum(dim=0) makes the late positions look easy, because few texts are that long.
# F.cross_entropy(..., ignore_index=pad) with a mean gives one number for the whole batch; here the mean per column is asked.
# In a trained language model this curve falls: the more context, the better the guess. If it is flat, the model does not
#   use its context (are the masks too strict?).
# <<< HIDE
