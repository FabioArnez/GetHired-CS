"""np07 · Linear Regression: Closed Form, Ridge, Gradient Descent  (medium · 25 min)

Skills: least squares with lstsq/solve (never inv), unpenalized bias, batch GD     Similar: sklearn Ridge
Why it matters: the "hello world" of ML-from-scratch rounds, and a vehicle for the questions
interviewers actually care about: conditioning, why not invert X^T X, what ridge does to the
spectrum, and when gradient descent converges (learning rate vs curvature).

Problem
-------
X has shape (N, D), y has shape (N,). The model is y_hat = X @ w + b with w (D,) and a scalar
bias b. Implement

    fit_ols(X, y) -> (w, b)
        Minimize ||X w + b - y||^2. Append a column of ones to X and use np.linalg.lstsq
        (never np.linalg.inv). If X has linearly dependent columns the minimizer is not
        unique: return any minimizer (the tests check the predictions and the normal equations).

    fit_ridge(X, y, lam) -> (w, b)
        Minimize ||X w + b - y||^2 + lam * ||w||^2 with lam > 0. The bias is NOT penalized.
        Solve a D x D linear system with np.linalg.solve.

    fit_gd(X, y, lr, n_steps) -> (w, b, losses)
        Batch gradient descent on L(w, b) = (1 / (2N)) * ||X w + b - y||^2, starting from
        w = 0, b = 0, with a fixed learning rate. losses is an array of length n_steps whose
        entry t is L evaluated BEFORE update t (so losses[0] = mean(y**2) / 2).

w is returned as a (D,) float array and b as a Python float.

Examples
--------
    X = np.array([[0.], [1.], [2.]]);  y = np.array([1., 3., 5.])
    fit_ols(X, y)                         -> (array([2.]), 1.0)
    fit_ridge(X, y, lam=2.0)              -> (array([1.]), 2.0)
    fit_gd(X, y, lr=0.1, n_steps=500)     -> (approx [2.], approx 1.0, losses)
                                             with losses[0] = 35/6 = 5.8333

Aim for
-------
Closed forms in O(N D^2 + D^3); GD in O(N D) per step. No matrix inverse anywhere.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Absorb the bias: A = np.hstack([X, np.ones((N, 1))]) turns X w + b into A @ theta with "
    "theta = [w, b]. np.linalg.lstsq(A, y, rcond=None)[0] is theta.",
    "Ridge without penalizing b: for any fixed w the best b is mean(y) - mean(X, axis=0) @ w. "
    "Substituting it gives the same problem on CENTERED data Xc, yc, with no bias at all.",
    "Ridge: w = solve(Xc.T @ Xc + lam * I, Xc.T @ yc); b = y.mean() - X.mean(0) @ w. "
    "GD: r = X @ w + b - y; grad_w = X.T @ r / N; grad_b = r.mean().",
]
# <<< HIDE


def fit_ols(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    A = np.hstack([X, np.ones((X.shape[0], 1))])  # (N, D + 1): the bias is a constant feature
    # lstsq uses an SVD: it works for rank-deficient A (minimum-norm solution) and never forms
    # A^T A, whose condition number is the SQUARE of A's.
    theta, *_ = np.linalg.lstsq(A, y, rcond=None)
    return theta[:-1], float(theta[-1])
    # <<< SOLUTION


def fit_ridge(X: np.ndarray, y: np.ndarray, lam: float) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    x_mean, y_mean = X.mean(axis=0), y.mean()
    Xc, yc = X - x_mean, y - y_mean  # centering removes the (unpenalized) bias from the problem
    D = X.shape[1]
    # Xc^T Xc + lam I is symmetric positive definite for lam > 0: solve (or Cholesky), never inv.
    w = np.linalg.solve(Xc.T @ Xc + lam * np.eye(D), Xc.T @ yc)
    b = y_mean - x_mean @ w  # optimal bias for this w
    return w, float(b)
    # <<< SOLUTION


def fit_gd(X: np.ndarray, y: np.ndarray, lr: float, n_steps: int) -> tuple[np.ndarray, float, np.ndarray]:
    # >>> SOLUTION
    N, D = X.shape
    w, b = np.zeros(D), 0.0
    losses = np.empty(n_steps)
    for t in range(n_steps):  # the loop over STEPS is fine; each step is vectorized
        r = X @ w + b - y  # residuals (N,)
        losses[t] = 0.5 * np.mean(r**2)
        w = w - lr * (X.T @ r) / N  # dL/dw = X^T r / N
        b = b - lr * r.mean()  # dL/db = mean(r)
    return w, float(b), losses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why not inv: np.linalg.inv(X.T @ X) @ X.T @ y (1) squares the condition number
#   (cond(X^T X) = cond(X)^2), so with cond(X) = 1e8 you have lost all 16 digits; (2) is slower
#   and less accurate than solving; (3) crashes or returns garbage when X^T X is singular
#   (duplicate / collinear features, D > N). Ranking: lstsq (SVD) or QR for robustness,
#   solve / Cholesky on the normal equations when X is well conditioned and N >> D (fastest).
# Complexity: lstsq O(N D^2); normal equations O(N D^2 + D^3); GD O(N D) per step.
# Ridge through the SVD X = U S V^T (centered): w = V diag(s / (s^2 + lam)) U^T y. Directions with
#   small singular values s are shrunk the most: ridge is a smooth low-pass filter on the
#   spectrum (compare PCA regression, which is a hard cut-off, np10). Bayesian view: ridge is the
#   MAP estimate under a Gaussian prior w ~ N(0, (sigma^2 / lam) I).
# Why not penalize b: shifting y by a constant should shift the prediction by the same constant;
#   a penalized bias breaks this translation equivariance. That is also why sklearn centers.
# GD convergence: L is quadratic with Hessian H = A^T A / N. GD converges iff lr < 2 / lambda_max(H),
#   and the error shrinks like (1 - lr * lambda_min)^t, so the number of steps scales with the
#   condition number lambda_max / lambda_min. That is why we standardize features (and one
#   intuition for Adam / preconditioning). The zero initialization also means GD converges to
#   the MINIMUM-NORM solution when X is rank deficient (implicit regularization).
# Pitfalls: forgetting the bias column; shapes (N,) vs (N, 1) for y (y[:, None] turns
#   X @ w - y into an (N, N) matrix via broadcasting!); penalizing the bias in ridge.
# Follow-ups:
#   * Closed form for ridge WITH the bias column: solve (A^T A + lam P) theta = A^T y with
#     P = diag(1, ..., 1, 0).
#   * Choose lam: k-fold CV, or efficient leave-one-out via the hat matrix.
#   * Weighted least squares / heteroscedastic noise: rescale rows by sqrt(weight).
#   * Uncertainty (Bayesian linear regression): posterior covariance sigma^2 (A^T A + lam I)^-1
#     gives predictive variance x^T Sigma x: small near the data, large far away (a simple
#     epistemic-uncertainty / OoD signal).
# Related: np08 (logistic regression), np10 (PCA / SVD), np13 (gradient checking).
# <<< HIDE
