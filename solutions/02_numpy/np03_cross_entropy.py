"""np03 · One-Hot, Cross-Entropy and Its Gradient  (medium · 20 min)

Skills: fancy indexing, log-sum-exp stability, deriving a gradient by hand     Similar: nn.CrossEntropyLoss
Why it matters: the loss behind every classifier and every LLM. Writing it from logits without
overflow, and deriving d loss / d logits = softmax - onehot on the whiteboard, is a standard
ML-coding and ML-theory question; the finite-difference check is how you prove it works.

Problem
-------
Logits have shape (N, C) (N examples, C classes); labels y have shape (N,), integers in [0, C).
Implement

    one_hot(y, num_classes)       -> (N, C) float64 array, 1.0 at [i, y[i]] and 0.0 elsewhere
    cross_entropy(logits, y)      -> float,  L = -(1/N) * sum_i log softmax(logits[i])[y[i]]
    cross_entropy_grad(logits, y) -> (N, C), dL/dlogits = (softmax(logits) - one_hot(y, C)) / N

cross_entropy must be numerically stable: logits of size 1000 must not overflow, and a
confidently wrong prediction must give a large finite loss, never inf or nan. Do not compute
log(softmax(x)) as two steps; use log_softmax(x) = x - logsumexp(x) (see np02). Mind the 1/N:
the loss is a mean, so the gradient has a 1/N too.

Examples
--------
    one_hot(np.array([2, 0]), 3)                            -> [[0., 0., 1.], [1., 0., 0.]]
    cross_entropy(np.zeros((4, 10)), np.array([0, 1, 2, 3]))  -> log(10) = 2.3026
    cross_entropy(np.array([[1000., 0.]]), np.array([1]))     -> 1000.0      (naive: inf)
    cross_entropy_grad(np.array([[0., 0.]]), np.array([0]))   -> [[-0.5, 0.5]]

Shapes
------
    logits (N, C) float64,  y (N,) int  ->  loss: Python float,  grad: (N, C)

Aim for
-------
No Python loops. Pick the log-probability of the true class with fancy indexing
logp[np.arange(N), y] instead of multiplying by the one-hot matrix.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "one_hot: np.eye(C)[y] picks row y[i] of the identity for each i. Or allocate zeros (N, C) and "
    "assign 1.0 at the positions (np.arange(N), y).",
    "Stable log-probabilities: m = logits.max(axis=1, keepdims=True); "
    "logp = logits - m - log(sum(exp(logits - m), axis=1, keepdims=True)).",
    "loss = -logp[np.arange(N), y].mean(). Gradient: softmax = exp(logp), then subtract 1 at "
    "(np.arange(N), y) and divide everything by N.",
]


def _log_softmax(z: np.ndarray) -> np.ndarray:
    m = z.max(axis=1, keepdims=True)  # (N, 1): the largest exponent becomes exp(0) = 1
    return z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
# <<< HIDE


def one_hot(y: np.ndarray, num_classes: int) -> np.ndarray:
    # >>> SOLUTION
    out = np.zeros((len(y), num_classes), dtype=np.float64)
    out[np.arange(len(y)), y] = 1.0  # pairs (i, y[i]): advanced indexing with two index arrays
    return out
    # <<< SOLUTION


def cross_entropy(logits: np.ndarray, y: np.ndarray) -> float:
    # >>> SOLUTION
    logp = _log_softmax(logits)  # (N, C), finite even for logits of size 1000
    return float(-logp[np.arange(len(y)), y].mean())  # gather the true class, then average
    # <<< SOLUTION


def cross_entropy_grad(logits: np.ndarray, y: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    N = len(y)
    g = np.exp(_log_softmax(logits))  # softmax probabilities (N, C)
    g[np.arange(N), y] -= 1.0  # softmax - one_hot, without allocating the one-hot matrix
    return g / N  # the loss is a MEAN over N examples
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Derivation (say it out loud): for one example, L = -z_y + logsumexp(z). The derivative of
#   logsumexp(z) w.r.t. z_j is softmax(z)_j, and the derivative of -z_y is -1[j == y].
#   So dL/dz = softmax(z) - onehot(y); averaging over N examples divides by N.
# Complexity: O(N C) time and memory.
# Pitfalls:
#   * log(softmax(z)): softmax underflows to exactly 0 for a logit 1000 below the max, and
#     log(0) = -inf. log_softmax via logsumexp returns -1000 exactly.
#   * logp[:, y] instead of logp[np.arange(N), y]: the first is an (N, N) matrix (every row
#     indexed by every label). Its mean is a plausible-looking wrong number.
#   * Forgetting the 1/N in the gradient: the finite-difference check catches it immediately.
#   * Integer labels as float (y = np.array([1., 0.])) cannot be used as indices: cast with
#     y.astype(int).
# Finite-difference check (np13): perturb one logit by +-h, (L(z+h) - L(z-h)) / (2h) has error
#   O(h^2); h ~ 1e-5 in float64 balances truncation and round-off error.
# Follow-ups:
#   * Label smoothing: target q = (1 - eps) onehot + eps / C; loss -sum q log p; gradient
#     softmax - q. The same code with a soft target.
#   * Binary case: with two classes this reduces to the sigmoid / BCE of np08.
#   * Temperature: logits / T; the gradient w.r.t. the logits gets a factor 1/T.
#   * PyTorch: F.cross_entropy(logits, y) takes raw logits and integer labels; never apply a
#     softmax before it. For LLMs the same loss is applied per token with N = B * T.
#   * Calibration link: the cross-entropy is a strictly proper scoring rule, which is why the
#     NLL is a standard calibration metric next to ECE.
# Related: np02 (logsumexp), np08 (logistic regression), np12 (MLP backprop), np13 (grad check).
# <<< HIDE
