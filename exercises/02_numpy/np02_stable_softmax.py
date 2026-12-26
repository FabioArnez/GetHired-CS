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
Vectorised code, no Python loops. Write logsumexp first and reuse it.
"""

from __future__ import annotations

import numpy as np


def logsumexp(x: np.ndarray, axis: int = -1, keepdims: bool = False) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def log_softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
