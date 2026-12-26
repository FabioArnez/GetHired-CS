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

# >>> HIDE
HINTS = [
    "Try each function on torch.tensor([[1000.0, 0.0]]) and torch.tensor([[-1000.0, 0.0]]) with targets "
    "chosen so that the prediction is confidently WRONG. Which intermediate first becomes 0 or inf? "
    "(exp overflows float32 above about 88.7; exp underflows to 0 below about -103.)",
    "Subtracting the max makes softmax safe from overflow, but a tiny probability still underflows to 0, "
    "and log(0) = -inf. Stay in log space: log softmax(x) = x - logsumexp(x).",
    "logsumexp(x) = m + log(sum exp(x - m)) with m = max(x): every exponent is <= 0 and one equals 0, so "
    "the sum is in [1, n]. If m is -inf (fully masked row), replace it by 0 to avoid (-inf) - (-inf) = nan.",
    "BCE: -[y log s(z) + (1-y) log(1-s(z))] = softplus(z) - y z, and softplus(z) = max(z, 0) + "
    "log1p(exp(-|z|)) never overflows. Clamping p to [eps, 1-eps] is NOT a fix: wrong values, zero gradient.",
]
# <<< HIDE


def softmax(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    z = x - x.amax(dim=dim, keepdim=True)
    e = z.exp()
    return e / e.sum(dim=dim, keepdim=True)


def logsumexp(x: torch.Tensor, dim: int = -1) -> torch.Tensor:
    # >>> SOLUTION
    m = x.amax(dim=dim, keepdim=True)
    # A fully masked slice has m = -inf, and (-inf) - (-inf) = nan; shifting by 0 there is harmless
    # because every exp(x - 0) is exactly 0 and log(0) = -inf is the right answer.
    m = torch.where(torch.isfinite(m), m, torch.zeros_like(m))
    return (x - m).exp().sum(dim=dim).log() + m.squeeze(dim)
    # === STUB
    # return x.exp().sum(dim=dim).log()
    # <<< SOLUTION


def cross_entropy(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # Stay in log space: log p = z - logsumexp(z). Never take the log of a probability that may
    # have underflowed to zero.
    log_probs = logits - logsumexp(logits, dim=1).unsqueeze(1)
    picked = log_probs.gather(1, targets.unsqueeze(1)).squeeze(1)
    return -picked.mean()
    # === STUB
    # probs = softmax(logits, dim=1)
    # picked = probs.gather(1, targets.unsqueeze(1)).squeeze(1)
    # return -picked.log().mean()
    # <<< SOLUTION


def bce_with_logits(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # -[y log s(z) + (1 - y) log(1 - s(z))] = softplus(z) - y * z, with the stable softplus
    # softplus(z) = max(z, 0) + log1p(exp(-|z|)): the exponent is never positive.
    softplus = logits.clamp(min=0) + torch.log1p(torch.exp(-logits.abs()))
    return (softplus - targets * logits).mean()
    # === STUB
    # p = torch.sigmoid(logits)
    # return -(targets * torch.log(p) + (1 - targets) * torch.log(1 - p)).mean()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. logsumexp as log(sum(exp(x))). exp overflows float32 for x > ~88.7 (inf, then log(inf) = inf) and
#    underflows to 0 for x < ~-103 (log(0) = -inf). Symptom: inf/-inf "energies" for moderately large
#    inputs. Find it: evaluate on x = 100 and x = -200 and compare with torch.logsumexp.
#    Fix: shift by the max, m + log(sum(exp(x - m))), with the -inf guard for fully masked rows.
# 2. cross_entropy as -log(softmax(z)[y]). The softmax IS max-shifted, so it never overflows, but the
#    probability of a confidently wrong class underflows to exactly 0 and log(0) = -inf: loss inf,
#    gradient nan (0 * inf in the backward of log), and one nan step poisons every weight through the
#    optimizer. Find it: the first inf appears exactly when some logit gap exceeds ~100; print the
#    minimum picked probability. Fix: log_softmax = z - logsumexp(z) (or F.log_softmax / F.cross_entropy,
#    which also have a fused, stable backward: softmax(z) - onehot(y)).
# 3. BCE through sigmoid then log. sigmoid(z) rounds to exactly 1.0 in float32 for z > ~17, so
#    log(1 - p) = -inf; with y = 1 the term is 0 * (-inf) = nan, with y = 0 it is inf. Fix: the
#    softplus form softplus(z) - y z. Clamping p to [1e-7, 1 - 1e-7] hides the nan but caps the loss
#    (~16 instead of 50 for a confidently wrong logit of 50) and zeroes the gradient exactly where
#    the model is most wrong.
#
# Method
# * Reproduce with a fixed seed, then register a hook or wrap the step with
#   torch.autograd.set_detect_anomaly(True) to find the first op producing nan.
# * Log max |logit| per step: nan losses usually follow a steady growth of logit magnitude.
# * Test numerics with extreme inputs, not random normal ones: +-50, +-1000, fully masked rows.
#
# Follow-ups
# * Why does F.cross_entropy take logits, not probabilities? Stability (log-space) and a cheap exact
#   gradient softmax - onehot. Passing softmax outputs into it is a different classic bug (db01).
# * float16/bfloat16: exp overflows above ~11 (fp16), so the max shift matters even more; bf16 has the
#   range of fp32 but ~3 significant digits, so accumulate sums in fp32.
# * Gradient of logsumexp is softmax: stable forward -> stable backward.
# Related: np02 (stable softmax), db02 (masking with -inf), db10 (silent broadcasting).
# <<< HIDE
