"""np08 · Logistic Regression from Scratch  (medium · 25 min)

Skills: stable sigmoid and softplus, loss from logits, gradient, GD loop     Similar: sklearn LogisticRegression
Why it matters: the smallest complete "model + loss + gradient + training loop" you can be
asked to write live. Interviewers probe the numerics (log(0), exp overflow), the gradient
(why it is X^T (p - y) / N), and what happens on separable data.

Problem
-------
X has shape (N, D), labels y have shape (N,) with values in {0, 1}. The model is
p = sigmoid(z) with logits z = X @ w + b, w (D,), b scalar. Implement

    sigmoid(z) -> array shaped like z, 1 / (1 + exp(-z)). No overflow warning for any
        float z (e.g. z = -1000 or +1000). Careful: np.where evaluates BOTH branches.

    logistic_loss(w, b, X, y, l2=0.0) -> float
        L = mean_i [ log(1 + exp(z_i)) - y_i * z_i ] + (l2 / 2) * ||w||^2
        which is the mean binary cross-entropy -[y log p + (1 - y) log(1 - p)] rewritten in
        terms of the logits. The bias is not regularised. Must stay finite for |z| ~ 1000.

    logistic_grad(w, b, X, y, l2=0.0) -> (grad_w (D,), grad_b float), the gradient of L.

    fit_logistic(X, y, lr=0.5, n_steps=200, l2=0.0) -> (w, b)
        Batch gradient descent on L from w = 0, b = 0 with a fixed learning rate.

    predict_proba(X, w, b) -> (N,) probabilities P(y = 1 | x).

Examples
--------
    sigmoid(np.array([0., 1000., -1000.]))                -> [0.5, 1.0, 0.0]
    logistic_loss(np.zeros(2), 0.0, np.ones((3, 2)), np.array([0., 1., 1.]))  -> log(2) = 0.6931
    logistic_loss(np.array([1000.]), 0.0, np.array([[1.], [-1.]]), np.array([0., 1.]))
                                                           -> 1000.0   (naive BCE: inf)

Aim for
-------
Vectorised loss and gradient (O(N D) each); np.logaddexp(0, z) is a stable log(1 + exp(z)).
"""

from __future__ import annotations

import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def logistic_loss(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> float:
    # TODO: your code here
    raise NotImplementedError


def logistic_grad(
    w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0
) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError


def fit_logistic(
    X: np.ndarray, y: np.ndarray, lr: float = 0.5, n_steps: int = 200, l2: float = 0.0
) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError


def predict_proba(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
