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

# >>> HIDE
HINTS = [
    "Forward substitution: row i of L X = B reads L[i, :i] @ X[:i] + L[i, i] X[i] = B[i], so "
    "X[i] = (B[i] - L[i, :i] @ X[:i]) / L[i, i]. Rows are solved in order; each step is vectorized over K.",
    "mvn_logpdf: L = np.linalg.cholesky(cov); solve L Z = (x - mean).T, a (D, N) right-hand side. "
    "The Mahalanobis term is (Z ** 2).sum(axis=0) and log det(cov) = 2 * np.log(np.diag(L)).sum().",
    "KL: with L0, L1 the Cholesky factors, tr(cov1^{-1} cov0) = |L1^{-1} L0|_F^2 = (solve_lower(L1, L0) ** 2).sum(), "
    "and the mean term is |solve_lower(L1, mean1 - mean0)|^2.",
]
# <<< HIDE


def solve_lower(L: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    B = np.asarray(B, dtype=np.float64)
    X = np.zeros_like(B)
    for i in range(L.shape[0]):
        # L[i, :i] @ X[:i] works for X of shape (D,) and (D, K): it contracts the row axis.
        X[i] = (B[i] - L[i, :i] @ X[:i]) / L[i, i]
    return X
    # <<< SOLUTION


def mvn_logpdf(x: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    D = mean.shape[0]
    L = np.linalg.cholesky(cov)  # raises LinAlgError if cov is not positive definite
    z = solve_lower(L, (x - mean).T)  # (D, N): whitened residuals
    maha = np.sum(z**2, axis=0)  # (N,)
    log_det = 2.0 * np.sum(np.log(np.diag(L)))  # never forms det(cov): no under/overflow
    return -0.5 * (D * np.log(2.0 * np.pi) + log_det + maha)
    # <<< SOLUTION


def gaussian_kl(mean0: np.ndarray, cov0: np.ndarray, mean1: np.ndarray, cov1: np.ndarray) -> float:
    # >>> SOLUTION
    D = mean0.shape[0]
    L0 = np.linalg.cholesky(cov0)
    L1 = np.linalg.cholesky(cov1)
    M = solve_lower(L1, L0)  # L1^{-1} L0, and tr(cov1^{-1} cov0) = |L1^{-1} L0|_F^2
    trace_term = np.sum(M**2)
    z = solve_lower(L1, mean1 - mean0)
    maha = np.sum(z**2)
    log_det0 = 2.0 * np.sum(np.log(np.diag(L0)))
    log_det1 = 2.0 * np.sum(np.log(np.diag(L1)))
    return float(0.5 * (trace_term + maha - D + log_det1 - log_det0))
    # <<< SOLUTION


def gaussian_entropy(cov: np.ndarray) -> float:
    # >>> SOLUTION
    D = cov.shape[0]
    L = np.linalg.cholesky(cov)
    return float(0.5 * D * (1.0 + np.log(2.0 * np.pi)) + np.sum(np.log(np.diag(L))))  # 0.5 log det = sum log diag
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: Cholesky is D^3 / 3 flops (half of LU), a triangular solve is D^2 per right-hand side.
#   Forming inv(cov) is more work, less accurate, and never needed: you only ever need cov^{-1} v.
# * Why not det: det(1e-8 * I_50) = 1e-400 underflows to 0 and log gives -inf; det(1e8 * I_50)
#   overflows. sum(log(diag(L))) is fine for both. np.linalg.slogdet also avoids this, but the
#   Cholesky gives you the log-det and the solves from one factorization. In SciPy/PyTorch the
#   triangular solve is scipy.linalg.solve_triangular / torch.linalg.solve_triangular (or
#   cho_solve / torch.cholesky_solve).
# * Cholesky failing = the matrix is not (numerically) positive definite. Standard fix: add
#   "jitter" eps * I (GPs, GMMs, np20's ridge).
# * Pitfalls: using L^T instead of L in the solve; forgetting the factor 2 in log det; mixing up
#   which covariance is inverted in the KL (it is cov1, the second argument).
# Follow-ups
#   - "Why is KL asymmetric, and which one do you minimize?" KL(p || q) = E_p[log p - log q] is an
#     expectation under p. Forward KL, min_q KL(p || q) (maximum likelihood), punishes q for missing
#     any mass of p: q becomes mass-covering / mean-seeking (it spreads over all modes). Reverse KL,
#     min_q KL(q || p) (variational inference), punishes q for putting mass where p has little:
#     q becomes mode-seeking / zero-forcing and underestimates variance. The docstring example
#     shows the asymmetry: 0.318 vs 0.807.
#   - "Diagonal Gaussian vs N(0, I) (the VAE term)?": 0.5 * sum(s^2 + m^2 - 1 - log s^2).
#   - "Sample from N(m, cov)?": m + L @ eps with eps ~ N(0, I): the same Cholesky factor (np18).
#   - "KL between mixtures?": no closed form; Monte Carlo (np21) or bounds.
#   - "Is KL a distance?": no -- not symmetric, no triangle inequality, infinite when supports differ.
#     Contrast with the characteristic-function distance of np22 (a proper metric, always finite).
# Related: np18 (sampling), np20 (GMM with EM), np21 (Monte Carlo), np22 (Epps-Pulley).
# <<< HIDE
