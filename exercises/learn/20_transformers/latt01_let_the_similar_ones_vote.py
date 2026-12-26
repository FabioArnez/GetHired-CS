"""latt01 · Let the Similar Ones Vote  (easy · 8 min)

Lesson: Attention is a soft lookup (learn/20_transformers)
Kind: complete the missing lines.

Problem
-------
You have n known examples. `examples` has shape (n, d), one vector per example, and `labels` has shape (n,): the number
of the class of each (int64, from 0 to n_classes - 1). A new example `new`, of shape (d,), has no label. Let the known
ones vote on it with a soft lookup:

  * the score of a known example is its dot product with `new`, divided by the square root of d;
  * the shares of the known examples are the softmax of their scores;
  * the chance of a class is the sum of the shares of all known examples of that class.

Return two tensors: the shares, shape (n,), and the chances, shape (n_classes,). A class without a known example has the
chance 0.

Examples
--------
    new      = [2., 0., 0., 0.]              d = 4, so the scores are divided by 2
    examples = [[3., 1., 1., 0.],            score 3
                [3., 0., 5., 1.],            score 3
                [-40., 1., 0., 0.],          score -40
                [3., 0., 0., 7.]]            score 3
    labels   = [2, 0, 1, 2]

    vote(new, examples, labels, 4)
        ->  shares   [1/3, 1/3, 0, 1/3]
            chances  [1/3, 0, 2/3, 0]        (0 where it is too small to be seen)

Constraints
-----------
n and d are at least 1. Do not loop over the examples.

Aim for
-------
O(n * d) time. Say what plays the role of the query, the keys and the values, and the shape of each.
"""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F


def vote(
    new: torch.Tensor, examples: torch.Tensor, labels: torch.Tensor, n_classes: int
) -> tuple[torch.Tensor, torch.Tensor]:
    # 1. compare: one scaled score per known example, shape (n,)
    # TODO: your code here
    raise NotImplementedError
    # 2. share: positive numbers that add up to 1 over the known examples
    shares = scores.softmax(dim=0)
    # 3. mix: the value of a known example is a row with a 1 at its class and 0 elsewhere
    votes = F.one_hot(labels, n_classes).to(shares.dtype)  # (n, n_classes)
    # TODO: your code here
    raise NotImplementedError
    return shares, chances
