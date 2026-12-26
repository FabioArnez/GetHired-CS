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


def one_hot(y: np.ndarray, num_classes: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def cross_entropy(logits: np.ndarray, y: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def cross_entropy_grad(logits: np.ndarray, y: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
