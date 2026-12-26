"""np07 · Linear Regression: Closed Form, Ridge, Gradient Descent  (medium · 25 min)

Skills: least squares with lstsq/solve (never inv), unpenalised bias, batch GD     Similar: sklearn Ridge
Why it matters: the "hello world" of ML-from-scratch rounds, and a vehicle for the questions
interviewers actually care about: conditioning, why not invert X^T X, what ridge does to the
spectrum, and when gradient descent converges (learning rate vs curvature).

Problem
-------
X has shape (N, D), y has shape (N,). The model is y_hat = X @ w + b with w (D,) and a scalar
bias b. Implement

    fit_ols(X, y) -> (w, b)
        Minimise ||X w + b - y||^2. Append a column of ones to X and use np.linalg.lstsq
        (never np.linalg.inv). If X has linearly dependent columns the minimiser is not
        unique: return any minimiser (the tests check the predictions and the normal equations).

    fit_ridge(X, y, lam) -> (w, b)
        Minimise ||X w + b - y||^2 + lam * ||w||^2 with lam > 0. The bias is NOT penalised.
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


def fit_ols(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError


def fit_ridge(X: np.ndarray, y: np.ndarray, lam: float) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError


def fit_gd(X: np.ndarray, y: np.ndarray, lr: float, n_steps: int) -> tuple[np.ndarray, float, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
