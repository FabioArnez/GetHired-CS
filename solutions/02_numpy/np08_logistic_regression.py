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

# >>> HIDE
HINTS = [
    "sigmoid: with e = exp(-|z|) (always <= 1, never overflows), sigmoid(z) = 1 / (1 + e) for "
    "z >= 0 and e / (1 + e) for z < 0.",
    "Loss: log(1 + exp(z)) is 'softplus'; np.logaddexp(0, z) computes it without overflow. "
    "Then L = mean(softplus(z) - y * z) + 0.5 * l2 * w @ w.",
    "d softplus(z) / dz = sigmoid(z), so dL/dz_i = (sigmoid(z_i) - y_i) / N. Chain rule: "
    "grad_w = X.T @ (p - y) / N + l2 * w, grad_b = mean(p - y).",
]
# <<< HIDE


def sigmoid(z: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(-np.abs(z))  # in (0, 1]: exp of a non-positive number never overflows
    # Both branches below are safe to evaluate everywhere, so np.where is fine here.
    return np.where(z >= 0, 1.0 / (1.0 + e), e / (1.0 + e))
    # <<< SOLUTION


def logistic_loss(w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0) -> float:
    # >>> SOLUTION
    z = X @ w + b  # logits (N,)
    # -[y log p + (1 - y) log(1 - p)] = log(1 + e^z) - y z, and np.logaddexp(0, z) = log(e^0 + e^z)
    nll = np.mean(np.logaddexp(0.0, z) - y * z)
    return float(nll + 0.5 * l2 * (w @ w))
    # <<< SOLUTION


def logistic_grad(
    w: np.ndarray, b: float, X: np.ndarray, y: np.ndarray, l2: float = 0.0
) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    r = sigmoid(X @ w + b) - y  # (N,) dL/dz up to the 1/N: "prediction minus target"
    N = len(y)
    return X.T @ r / N + l2 * w, float(r.mean())
    # <<< SOLUTION


def fit_logistic(
    X: np.ndarray, y: np.ndarray, lr: float = 0.5, n_steps: int = 200, l2: float = 0.0
) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(n_steps):
        gw, gb = logistic_grad(w, b, X, y, l2)
        w, b = w - lr * gw, b - lr * gb
    return w, b
    # <<< SOLUTION


def predict_proba(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    # >>> SOLUTION
    return sigmoid(X @ w + b)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Derivation: per example l(z) = softplus(z) - y z, and softplus'(z) = sigmoid(z), so
#   dl/dz = sigmoid(z) - y. Chain rule through z = x^T w + b gives x (p - y) and (p - y).
#   Same "prediction minus target" form as softmax cross-entropy (np03) and linear regression
#   (np07): all three are generalised linear models with their canonical link.
# Complexity: O(N D) per loss / gradient evaluation.
# Numerics:
#   * 1 / (1 + np.exp(-z)) overflows for z = -1000 (exp(1000) = inf; the answer 0 is right but
#     NumPy warns). np.where(z >= 0, 1 / (1 + np.exp(-z)), np.exp(z) / (1 + np.exp(z))) still
#     warns, because np.where computes both branches on the whole array. Using exp(-|z|) fixes it.
#   * BCE computed from p: log(p) with p = sigmoid(1000) = 1.0 exactly gives log(1 - p) = -inf.
#     Always compute the loss from logits (PyTorch: BCEWithLogitsLoss, not BCELoss).
#   * Clipping p to [eps, 1 - eps] "works" but silently caps the loss and kills the gradient.
# Separable data: with l2 = 0 the MLE does not exist; the loss keeps decreasing as ||w|| -> inf
#   and predictions become over-confident. GD converges in direction to the max-margin (hard
#   SVM) solution (Soudry et al., 2018). l2 > 0 (a Gaussian prior, MAP) keeps w finite.
#   This is one reason models trained to zero training loss are over-confident, which
#   temperature scaling and label smoothing try to undo.
# Convexity: L is convex (Hessian X^T diag(p (1 - p)) X / N + l2 I is PSD), so GD with a small
#   enough lr finds the global minimum; Newton's method / IRLS converges in a few steps.
# Follow-ups:
#   * Multiclass: softmax regression, the gradient becomes X^T (P - Y) / N (np03).
#   * Class imbalance: weight positives, or tune the decision threshold (not 0.5).
#   * Calibration: logistic regression is well calibrated in-distribution when the model is
#     well specified; Platt scaling is exactly a 1-D logistic regression on a model's scores.
# Related: np03 (cross-entropy), np07 (GD on least squares), np13 (gradient checking).
# <<< HIDE
