"""lmod02 · A Panel of Judges  (medium · 15 min)

Lesson: A module is a set of named parameters (learn/19_training)
Kind: write it yourself.

Problem
-------
Several judges score the same examples. Each judge is a small trainable layer. How much each judge is trusted was decided
beforehand and is never trained.

`Panel(features, trust)` is an `nn.Module`. `trust` is a list of k positive numbers, one per judge.

  * `judges` holds k layers `nn.Linear(features, 1)`, with the starting values that the library gives them. Their weights
    are called `judges.0.weight`, `judges.1.weight` and so on.
  * `trust` is a tensor of shape (k,) and dtype float32: the given numbers divided by their sum. It must be saved with the
    model and must follow `.to(...)` and `.double()`, but no optimizer may ever change it.
  * `forward(x)` takes x of shape (n, features) and returns two tensors of shape (n,):
      - the verdict: the average of the k scores of each example, weighted by `trust`;
      - the spread: the largest minus the smallest of the k scores of each example.

Examples
--------
    panel = Panel(4, [1, 3])
    list(panel.state_dict())   ->  the names 'trust', 'judges.0.weight', 'judges.0.bias', 'judges.1.weight',
                                   'judges.1.bias', in any order
    panel.trust                ->  [0.25, 0.75]
    If the two judges give an example the scores 2 and 6, its verdict is 5 and its spread is 4.

Constraints
-----------
k is at least 1. With one judge the spread is 0.

Aim for
-------
A loop over the judges is fine, a loop over the examples is not. Say for every tensor why it is stored the way it is.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class Panel(nn.Module):
    def __init__(self, features: int, trust: list[float]):
        super().__init__()
        # TODO: your code here
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError
