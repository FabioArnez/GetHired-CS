"""db03 · Numerically Unstable Losses (3 bugs)  (medium · 20 min)

Skills: log-sum-exp trick, working in log space, float32 limits      Similar: torch.logsumexp, F.cross_entropy
Why it matters: hand-written losses appear in every research codebase (custom weighting, per-example
masks, uncertainty losses), and "the loss became nan after 3k steps" is one of the most common
debugging stories. Interviewers expect you to know where float32 overflows and underflows, and the
standard stable rewrites.

The situation
-------------
A training loop needs per-example control over its losses, so someone wrote them by hand:

  * `softmax(x, dim)`: the usual softmax (it subtracts the max, as it should).
  * `logsumexp(x, dim)`: log(sum_i exp(x_i)) along `dim`, which is removed from the shape, exactly like
    torch.logsumexp. A slice that is entirely -inf (a fully masked row) gives -inf.
  * `cross_entropy(logits, targets)`: mean over the batch of -log softmax(logits)[target];
    logits (N, C) float, targets (N,) int64. Same value as F.cross_entropy.
  * `bce_with_logits(logits, targets)`: mean of -[y log sigmoid(z) + (1 - y) log(1 - sigmoid(z))];
    logits and targets have the same shape, targets are floats in [0, 1].
    Same value as F.binary_cross_entropy_with_logits.

On a toy batch all four agree with PyTorch to 6 decimals. In real training the loss is fine at first,
then prints inf, then nan, and a few steps later every parameter is nan. It happens later with a
smaller learning rate, but it always happens once the model becomes confident. The logsumexp helper
(used by an energy-based loss elsewhere) returns inf for energies around 100. There are exactly 3 bugs.
Fix them so the functions agree with PyTorch for ALL finite inputs in float32, gradients included.

What the tests check
--------------------
  * Agreement with torch.logsumexp / F.cross_entropy / F.binary_cross_entropy_with_logits on moderate
    inputs, and on extreme ones (logits of magnitude 50 to 1000): finite values that match.
  * Gradients that are finite and match PyTorch's at extreme logits.
  * logsumexp over other dims, and over rows that are entirely -inf.

Aim for
-------
For each function say which float32 operation overflows or underflows first, and at what input size.
"""

from __future__ import annotations

import torch


def softmax(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    z = x - x.amax(dim=dim, keepdim=True)
    e = z.exp()
    return e / e.sum(dim=dim, keepdim=True)


def logsumexp(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    return x.exp().sum(dim=dim).log()


def cross_entropy(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    probs = softmax(logits, dim=1)
    picked = probs.gather(1, targets.unsqueeze(1)).squeeze(1)
    return -picked.log().mean()


def bce_with_logits(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    p = torch.sigmoid(logits)
    return -(targets * torch.log(p) + (1 - targets) * torch.log(1 - p)).mean()
