"""latt08 · A Number for Every Distance  (medium · 15 min)

Lesson: Telling positions apart (learn/20_transformers)
Kind: write it yourself.

Problem
-------
`scores` holds the attention scores of a text with itself, before the softmax: `scores[h, i, j]` is what head h gives to
the query at position i for the key at position j. Its shape is (heads, time, time).

Every head has one number for each distance. The distance is the position of the key minus the position of the query,

    d = j - i          (negative: the key stands before the query)

and `bias`, of shape (heads, 2 * reach + 1), holds the numbers for d = -reach, ..., -1, 0, 1, ..., reach, in this order.
A key that is farther away than `reach` gets the number for the end on its side: the first one for keys far before the
query, the last one for keys far behind it.

Return a new tensor of shape (heads, time, time): every score plus the number for its distance.

Examples
--------
    one head, reach = 1, bias = [[5, 0, 7]]            # before, same place, behind

    add_distance_bias(zeros of shape (1, 4, 4), bias)  ->  [[[0, 7, 7, 7],
                                                             [5, 0, 7, 7],
                                                             [5, 5, 0, 7],
                                                             [5, 5, 5, 0]]]

Constraints
-----------
`reach` is at least 0 and is not passed: it follows from the shape of `bias`. The text may be shorter or longer than
`reach`. Do not loop over heads or positions, and do not change the inputs. `bias` is trained, so gradients have to reach it.

Aim for
-------
One table of distances for all heads. Say its shape before you write it.
"""

from __future__ import annotations

import torch


def add_distance_bias(scores: torch.Tensor, bias: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
