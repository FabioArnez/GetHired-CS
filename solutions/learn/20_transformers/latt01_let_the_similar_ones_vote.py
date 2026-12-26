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

# >>> HIDE
HINTS = [
    "`new` is the query and each row of `examples` is a key. One dot product per row: (n, d) @ (d,) has shape (n,).",
    "The length that counts for the square root is that of the vectors, `examples.shape[1]`, not the number of examples.",
    "`votes` has one row per known example, with a 1 in the column of its class. These rows are the values: mix them with "
    "the shares.",
    "(n,) @ (n, n_classes) sums over the examples and leaves one number per class.",
]
# <<< HIDE


def vote(
    new: torch.Tensor, examples: torch.Tensor, labels: torch.Tensor, n_classes: int
) -> tuple[torch.Tensor, torch.Tensor]:
    # 1. compare: one scaled score per known example, shape (n,)
    # >>> SOLUTION
    scores = examples @ new / math.sqrt(examples.shape[1])
    # <<< SOLUTION
    # 2. share: positive numbers that add up to 1 over the known examples
    shares = scores.softmax(dim=0)
    # 3. mix: the value of a known example is a row with a 1 at its class and 0 elsewhere
    votes = F.one_hot(labels, n_classes).to(shares.dtype)  # (n, n_classes)
    # >>> SOLUTION
    chances = shares @ votes  # (n,) @ (n, n_classes) -> (n_classes,)
    # <<< SOLUTION
    return shares, chances


# >>> HIDE
# Notes
# -----
# Complexity: O(n * d) for the scores, O(n * n_classes) for the mixture, O(n) memory for the shares.
# The twist: the values are not vectors that somebody measured but one-hot rows. A mixture of one-hot rows is a list of
#   chances: every entry is a sum of shares, and all entries together add up to 1, because the shares do.
# The same sum without the rows of 0 and 1: torch.zeros(n_classes).index_add_(0, labels, shares), a sum per group. It
#   needs O(n) time and is the better choice for thousands of classes.
# Nothing is trained here, and still it classifies: a soft version of "ask the nearest neighbours". What can be trained is
#   the map that turns raw inputs into the vectors, so that examples of one class get large dot products.
# With n = 1 the single example gets the share 1, however badly it fits: softmax sees differences only.
# <<< HIDE
