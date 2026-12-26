"""np02 · Stable Softmax, Log-Softmax and LogSumExp  (easy · 15 min)

Skills: broadcasting with keepdims, the max-subtraction trick     Similar: every ML screen
Why it matters: asked verbatim in ML coding rounds, and the follow-up ("why does the
naive version overflow, and why is subtracting the max exact?") checks that you
understand floating point, not just the formula.

Problem
-------
Implement, for an array `x` of any shape, reducing over `axis`:

    logsumexp(x)   = log(sum_i exp(x_i))
    softmax(x)_i   = exp(x_i) / sum_j exp(x_j)
    log_softmax(x) = x_i - logsumexp(x)

All three must be numerically stable: no overflow for x = 1000, no -inf / nan from
log(0) for very negative logits. `logsumexp` removes the reduced axis unless
`keepdims=True`; `softmax` and `log_softmax` return an array shaped like `x`.
Use NumPy only (no scipy).

Examples
--------
    softmax(np.array([1.0, 2.0, 3.0]))         -> [0.0900, 0.2447, 0.6652]
    softmax(np.array([1000.0, 1000.0]))        -> [0.5, 0.5]        (naive: nan)
    log_softmax(np.array([0.0, -1000.0]))      -> [0.0, -1000.0]    (naive: -inf)
    logsumexp(np.zeros((2, 3)), axis=1)        -> [log 3, log 3]

Aim for
-------
Vectorized code, no Python loops. Write logsumexp first and reuse it.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "softmax(x) == softmax(x - c) for any constant c. Which c makes every exponent <= 0?",
    "logsumexp(x) = m + log(sum(exp(x - m))) with m = max(x). Keep the reduced axis (keepdims=True) "
    "so that m broadcasts against x.",
    "log_softmax = x - logsumexp(x, keepdims=True); softmax = exp(log_softmax). No division needed.",
]
# <<< HIDE


def logsumexp(x: np.ndarray, axis: int = -1, keepdims: bool = False) -> np.ndarray:
    # >>> SOLUTION
    m = np.max(x, axis=axis, keepdims=True)
    m = np.where(np.isfinite(m), m, 0.0)  # all -inf row: avoid (-inf) - (-inf) = nan
    out = m + np.log(np.sum(np.exp(x - m), axis=axis, keepdims=True))
    return out if keepdims else np.squeeze(out, axis=axis)
    # <<< SOLUTION


def log_softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # >>> SOLUTION
    return x - logsumexp(x, axis=axis, keepdims=True)
    # <<< SOLUTION


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # >>> SOLUTION
    return np.exp(log_softmax(x, axis=axis))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Shift invariance: exp(x_i - c) / sum_j exp(x_j - c) = exp(x_i) / sum_j exp(x_j).
#   With c = max(x) the largest exponent is exp(0) = 1, so the sum is in [1, n]: no overflow,
#   and the log of the sum is never log(0).
# * Computing log(softmax(x)) naively loses everything below ~1e-308: log_softmax via
#   logsumexp keeps -1000 exactly.
# * Gradient (asked as a follow-up): d softmax_i / d x_j = s_i (delta_ij - s_j), and for
#   cross-entropy with one-hot y, dL/dx = softmax(x) - y.
# * In PyTorch: torch.logsumexp, F.log_softmax — and nn.CrossEntropyLoss expects raw logits.
# <<< HIDE
