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

# >>> HIDE
HINTS = [
    "Three ways to store things: an nn.Parameter (trained), a buffer (saved and moved), a plain attribute (neither).",
    "A Python list hides the judges from the module. `nn.ModuleList([...])` registers them.",
    "`self.register_buffer('trust', t / t.sum())` with `t = torch.tensor(trust, dtype=torch.float32)`.",
    "Each judge returns (n, 1). Put them side by side with `torch.cat([...], dim=1)`, shape (n, k). Now every row is one "
    "example, and (n, k) @ (k,) is the weighted average.",
]
# <<< HIDE


class Panel(nn.Module):
    def __init__(self, features: int, trust: list[float]):
        super().__init__()
        # >>> SOLUTION
        self.judges = nn.ModuleList([nn.Linear(features, 1) for _ in trust])  # registered: trained, saved, moved
        given = torch.tensor(trust, dtype=torch.float32)  # (k,)
        self.register_buffer("trust", given / given.sum())  # saved and moved, never trained
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        scores = torch.cat([judge(x) for judge in self.judges], dim=1)  # k times (n, 1) -> (n, k)
        verdict = scores @ self.trust  # (n, k) @ (k,) -> (n,)
        spread = scores.amax(dim=1) - scores.amin(dim=1)  # (n,)
        return verdict, spread
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The twist: two kinds of state in one module. A parameter for `trust` would pass a quick look at the output, and the first
#   optimizer step would change it. A plain tensor would give the right numbers on the CPU, be lost in the saved file, and
#   fail after .to("cuda") or .double().
# An nn.Parameter with requires_grad=False also is saved, moved and left alone, but it still shows up in parameters(), so it
#   is counted as a weight and a later `requires_grad_(True)` on the model sets it free. A buffer says what is meant.
# Keep the last axis of the judges' output in mind: (n, 1) with torch.stack would give (n, k, 1) or (k, n, 1).
# The spread is a cheap sign of doubt: judges that start from different random values agree where they have seen data and
#   drift apart where they have not. The gym's track on uncertainty builds on that idea.
# Cost: k passes through a small layer, O(n * k * features).
# <<< HIDE
