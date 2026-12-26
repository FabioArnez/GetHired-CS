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

# >>> HIDE
HINTS = [
    "Run the model once and write down every contribution on the way: a list that starts with `x`.",
    "A part reads the stream, not `x` and not the previous contribution. Keep both: `added = part(stream)`, then the new "
    "stream.",
    "a / n + b / n = (a + b) / n: a sum may be divided piece by piece as long as every piece is divided by the same number. "
    "Here that is the length of the FINAL stream, one number per position, shape (time, 1).",
    "torch.stack(pieces) has shape (len(parts) + 1, time, dim). Divide by the length and multiply by `readout` once, for all "
    "pieces together.",
]
# <<< HIDE


def score_pieces(
    x: torch.Tensor, parts: list[Callable[[torch.Tensor], torch.Tensor]], readout: torch.Tensor
) -> torch.Tensor:
    # >>> SOLUTION
    stream = x
    pieces = [x]
    for part in parts:
        added = part(stream)  # (time, dim)
        stream = stream + added  # a new tensor: `+=` would write into x
        pieces.append(added)
    length = stream.pow(2).sum(dim=-1, keepdim=True).sqrt()  # (time, 1): one number per position
    return torch.stack(pieces) / length @ readout  # (len(parts) + 1, time, dim) @ (dim, vocab)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: the model itself, plus O(len(parts) * time * dim * vocab) for the projections and the memory for the pieces.
# Why it works: a matrix product distributes over a sum, (a + b) @ W = a @ W + b @ W. Without the residual paths there would
#   be no sum to take apart.
# The twist is the last normalization, which is not linear. Once the model has run, though, its divisor is a fixed number per
#   position. Treat it as a constant and the pieces add up again. (With a layer norm there is also a mean to subtract; that
#   can be done for each piece on its own, because the mean of a sum is the sum of the means.)
# Pitfalls: `stream += added` changes the caller's x, and pieces[0] with it; dividing each piece by its own length destroys
#   the sum; feeding a part with x instead of the stream gives the right shapes and another model.
# People who study what happens inside a language model use exactly this question: which part wrote the score of this token?
#   (The name is direct logit attribution.) A large piece says that the part pushed the score directly. It does not count
#   what the part did by changing the inputs of later parts.
# <<< HIDE
