"""np19 · Gaussians: Log-Density via Cholesky and KL Divergence  (medium · 30 min)

Skills: Cholesky, forward substitution, log-determinants without determinants    Similar: torch.distributions
Why it matters: Gaussian log-likelihoods and KLs are everywhere in uncertainty estimation, VAEs,
Kalman filters, Gaussian processes and world models with Gaussian latents. Interviewers want the
numerically sound version (Cholesky, triangular solves, sum of log-diagonal), not inv and det,
and they like the follow-up "which direction of KL, and why does it matter?".

Problem
-------
Implement, for a symmetric positive-definite covariance matrix (D, D):

  * solve_lower(L, B) -> X
        Solve L X = B by forward substitution. L (D, D) lower triangular with a non-zero diagonal;
        B is (D,) or (D, K) and X has the same shape as B. One Python loop over the D rows is
        fine; vectorize over the K right-hand sides.
  * mvn_logpdf(x, mean, cov) -> (N,)
        log N(x_n | mean, cov) for x (N, D), mean (D,):
            -0.5 * (D log(2 pi) + log det(cov) + (x - mean)^T cov^{-1} (x - mean))
  * gaussian_kl(mean0, cov0, mean1, cov1) -> float
        KL(N0 || N1) = 0.5 * (tr(cov1^{-1} cov0) + (mean1 - mean0)^T cov1^{-1} (mean1 - mean0)
                              - D + log det(cov1) - log det(cov0))
  * gaussian_entropy(cov) -> float
        differential entropy 0.5 * D * (1 + log(2 pi)) + 0.5 * log det(cov)

Rules: use np.linalg.cholesky and your solve_lower. Do NOT call np.linalg.inv, det, slogdet or
solve (the tests switch them off). With cov = L L^T:
    log det(cov) = 2 * sum(log(diag(L)))
    (x - m)^T cov^{-1} (x - m) = |z|^2   where L z = x - m.

Examples
--------
    mvn_logpdf(np.zeros((1, 1)), np.zeros(1), np.eye(1))   -> [-0.9189]   = -0.5 log(2 pi)
    gaussian_kl(np.zeros(1), np.eye(1), np.zeros(1), 4 * np.eye(1))   -> 0.3181   = log 2 + 1/8 - 1/2
    gaussian_kl(np.zeros(1), 4 * np.eye(1), np.zeros(1), np.eye(1))   -> 0.8069   = -log 2 + 2 - 1/2
    gaussian_entropy(np.eye(3))                                        -> 4.2568   = 1.5 (1 + log 2 pi)

Aim for
-------
O(D^3) once for each Cholesky factor, then O(N D^2) for the N solves; no matrix inverse.
"""

from __future__ import annotations

import numpy as np


def solve_lower(L: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def mvn_logpdf(x: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def gaussian_kl(mean0: np.ndarray, cov0: np.ndarray, mean1: np.ndarray, cov1: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def gaussian_entropy(cov: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError
