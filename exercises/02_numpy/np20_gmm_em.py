"""np20 · Gaussian Mixture Model with EM  (hard · 45 min)

Skills: log-sum-exp E-step, weighted-statistics M-step, monotone EM objective    Similar: Bishop PRML ch. 9
Why it matters: EM for a GMM is the textbook latent-variable algorithm, and implementing it
cleanly (in log space, with a covariance ridge, checking that the likelihood never goes down) is a
standard research-coding exercise. GMMs also appear as density models for OoD detection on
features, and EM is the template for variational inference and the free-energy view of learning.

Problem
-------
Model: p(x) = sum_k weights[k] * N(x | means[k], covs[k]) with K components in D dimensions.
Shapes: X (N, D), weights (K,), means (K, D), covs (K, D, D), resp (N, K).
`gaussian_logpdf(X, mean, cov) -> (N,)` is given (see np19 for how it works).

  * e_step(X, weights, means, covs) -> (resp, log_likelihood)
        resp[n, k] = p(component k | x_n) and log_likelihood = sum_n log p(x_n), a float.
        Work in log space: log_joint[n, k] = log weights[k] + log N(x_n | k), then log-sum-exp
        over k. Points far from every component must not give nan.
  * m_step(X, resp, reg=1e-6) -> (weights, means, covs)
        With N_k = sum_n resp[n, k]: weights = N_k / N, means[k] = sum_n resp[n, k] x_n / N_k,
        covs[k] = sum_n resp[n, k] (x_n - means[k])(x_n - means[k])^T / N_k + reg * I.
        (You may assume N_k > 0 for every k.)
  * farthest_point_init(X, n_components, rng) -> (K, D)
        Greedy farthest-point initialization: the first mean is X[i] for a random i; each next
        mean is the data point with the largest distance to its nearest already-chosen mean.
  * fit_gmm(X, n_components, rng, n_iter=200, tol=1e-8, reg=1e-6, init_means=None)
        -> (weights, means, covs, log_likelihoods)
        Start from the given init_means (or farthest_point_init(X, K, rng) when None), covs[k] =
        covariance of the whole data set (divide by N) + reg * I, uniform weights. Then repeat
        up to n_iter times: E-step (append its log-likelihood to the list); stop if it improved
        by less than tol over the previous one; otherwise M-step.

Examples
--------
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(-5, 1, (100, 2)), rng.normal(5, 1, (100, 2))])
    w, mu, S, lls = fit_gmm(X, 2, rng)
    # w ~ [0.5, 0.5], mu ~ [[-5, -5], [5, 5]] in some order, lls non-decreasing

Shapes
------
    log_joint (N, K) -> logsumexp over K -> (N,) ; resp = exp(log_joint - lse[:, None]) (N, K)
    N_k = resp.sum(0) (K,) ; means = resp.T @ X / N_k[:, None] (K, D)
    covs via einsum("nk,nd,ne->kde", resp, diff, diff) or a loop over K

Aim for
-------
Vectorized over N. A loop over the K components is fine. Assert (or at least check) that the
log-likelihood never decreases: it is the best EM debugging tool.
"""

from __future__ import annotations

import numpy as np


def gaussian_logpdf(X: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """log N(x_n | mean, cov) for each row of X (given). Uses a Cholesky factor, never inv/det."""
    D = mean.shape[0]
    L = np.linalg.cholesky(cov)
    z = np.linalg.solve(L, (X - mean).T)  # L is triangular (scipy.linalg.solve_triangular would exploit it)
    return -0.5 * (D * np.log(2.0 * np.pi) + 2.0 * np.sum(np.log(np.diag(L))) + np.sum(z**2, axis=0))


def e_step(
    X: np.ndarray, weights: np.ndarray, means: np.ndarray, covs: np.ndarray
) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError


def m_step(X: np.ndarray, resp: np.ndarray, reg: float = 1e-6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def farthest_point_init(X: np.ndarray, n_components: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def fit_gmm(
    X: np.ndarray,
    n_components: int,
    rng: np.random.Generator,
    n_iter: int = 200,
    tol: float = 1e-8,
    reg: float = 1e-6,
    init_means: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[float]]:
    # TODO: your code here
    raise NotImplementedError
