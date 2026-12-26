"""lmod01 · Score Every Pair  (easy · 10 min)

Lesson: A module is a set of named parameters (learn/19_training)
Kind: complete the missing lines.

Problem
-------
A library wants to know which book suits which reader. A reader is described by `left` numbers, a book by `right` numbers.
`PairScorer(left, right)` gives a score to every reader with every book, with two trainable tensors:

  * `weight`, shape (left, right): how much number p of a reader and number q of a book say together;
  * `bias`, shape (): one number that is added to every score.

    score[i, j] = bias + sum over p and q of  readers[i, p] * weight[p, q] * books[j, q]

`forward(readers, books)` takes tensors of shape (n, left) and (m, right) and returns the scores, shape (n, m).

The starting values are given: `weight` starts as the random tensor `start`, `bias` starts at 0. Both must be registered, so
that an optimizer finds them and `state_dict()` holds them under exactly these names.

Examples
--------
    scorer = PairScorer(2, 3)
    [name for name, _ in scorer.named_parameters()]       ->  ['weight', 'bias']
    scorer(torch.zeros(4, 2), torch.zeros(5, 3)).shape    ->  (4, 5), every score equal to the bias

    with weight = [[1, 0, 2], [0, 1, 0]] and bias = 10:
    scorer([[1, 1]], [[1, 1, 1], [0, 3, 0]])              ->  [[14, 13]]

Aim for
-------
No loop over readers or books. Say the shape of every product.
"""

from __future__ import annotations

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "What does a module look at when you write `self.weight = ...`? A plain tensor is not registered.",
    "Wrap both starting values in `nn.Parameter(...)`. A single number of shape () is `torch.zeros(())`.",
    "One matrix product adds over p: `readers @ self.weight` has shape (n, right). Which axis is left to add over?",
    "(n, right) @ (right, m) gives (n, m), so the books have to be transposed: `... @ books.T`. Then add the bias.",
]
# <<< HIDE


class PairScorer(nn.Module):
    def __init__(self, left: int, right: int):
        super().__init__()
        # a score adds up left * right products, so this keeps it near size 1 at the start
        start = torch.randn(left, right) / (left * right) ** 0.5
        # 1. register `weight` (it starts as `start`) and `bias` (one number, it starts at 0)
        # >>> SOLUTION
        self.weight = nn.Parameter(start)  # (left, right)
        self.bias = nn.Parameter(torch.zeros(()))  # ()
        # <<< SOLUTION

    def forward(self, readers: torch.Tensor, books: torch.Tensor) -> torch.Tensor:
        # 2. (n, left) and (m, right) -> (n, m)
        # >>> SOLUTION
        mixed = readers @ self.weight  # (n, left) @ (left, right) -> (n, right)
        return mixed @ books.T + self.bias  # (n, right) @ (right, m) -> (n, m)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# With `self.weight = start` alone the forward pass gives the same numbers and no error, and the optimizer never sees the
#   tensor. The names and shapes in state_dict() are the quickest check.
# Number of parameters: left * right + 1.
# Cost: O(n * left * right + n * m * right). Mixing the readers first is right when there are more books than readers;
#   otherwise mix the books first: self.weight @ books.T.
# nn.Bilinear in the library is a relative: it scores matched pairs (row i with row i), and has several outputs.
# With readers and books made by two networks this is the scoring step of many search and recommendation models.
# <<< HIDE
