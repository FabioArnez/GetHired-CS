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

# >>> HIDE
HINTS = [
    "E-step: build log_joint (N, K) with one gaussian_logpdf call per component plus np.log(weights). "
    "Then m = log_joint.max(1, keepdims=True); lse = m + log(sum(exp(log_joint - m), axis=1, keepdims=True)).",
    "resp = exp(log_joint - lse) (rows sum to 1); log_likelihood = lse.sum().",
    "M-step: Nk = resp.sum(0); means = (resp.T @ X) / Nk[:, None]; for each k: diff = X - means[k], "
    "covs[k] = (resp[:, k, None] * diff).T @ diff / Nk[k] + reg * np.eye(D).",
    "Farthest point: keep d = squared distance of every point to its nearest chosen mean; after choosing "
    "a new mean c, update d = np.minimum(d, ((X - c) ** 2).sum(1)) and pick np.argmax(d) next.",
]
# <<< HIDE


def gaussian_logpdf(X: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """log N(x_n | mean, cov) for each row of X (given). Uses a Cholesky factor, never inv/det."""
    D = mean.shape[0]
    L = np.linalg.cholesky(cov)
    z = np.linalg.solve(L, (X - mean).T)  # L is triangular (scipy.linalg.solve_triangular would exploit it)
    return -0.5 * (D * np.log(2.0 * np.pi) + 2.0 * np.sum(np.log(np.diag(L))) + np.sum(z**2, axis=0))


def e_step(
    X: np.ndarray, weights: np.ndarray, means: np.ndarray, covs: np.ndarray
) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    K = weights.shape[0]
    log_joint = np.stack(
        [np.log(weights[k]) + gaussian_logpdf(X, means[k], covs[k]) for k in range(K)], axis=1
    )  # (N, K)
    m = log_joint.max(axis=1, keepdims=True)  # shift: exp never overflows, the largest term is exp(0)
    lse = m + np.log(np.exp(log_joint - m).sum(axis=1, keepdims=True))  # (N, 1) = log p(x_n)
    resp = np.exp(log_joint - lse)  # posterior over components, rows sum to 1
    return resp, float(lse.sum())
    # <<< SOLUTION


def m_step(X: np.ndarray, resp: np.ndarray, reg: float = 1e-6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    N, D = X.shape
    Nk = resp.sum(axis=0)  # (K,) effective number of points per component
    weights = Nk / N
    means = (resp.T @ X) / Nk[:, None]  # (K, D)
    covs = np.empty((resp.shape[1], D, D))
    for k in range(resp.shape[1]):
        diff = X - means[k]  # (N, D)
        covs[k] = (resp[:, k, None] * diff).T @ diff / Nk[k] + reg * np.eye(D)  # ridge keeps it PD
    return weights, means, covs
    # <<< SOLUTION


def farthest_point_init(X: np.ndarray, n_components: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    chosen = [int(rng.integers(X.shape[0]))]
    d2 = np.sum((X - X[chosen[0]]) ** 2, axis=1)  # squared distance to the nearest chosen mean
    for _ in range(n_components - 1):
        nxt = int(np.argmax(d2))
        chosen.append(nxt)
        d2 = np.minimum(d2, np.sum((X - X[nxt]) ** 2, axis=1))
    return X[chosen].copy()
    # <<< SOLUTION


def fit_gmm(
    X: np.ndarray,
    n_components: int,
    rng: np.random.Generator,
    n_iter: int = 200,
    tol: float = 1e-8,
    reg: float = 1e-6,
    init_means: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[float]]:
    # >>> SOLUTION
    N, D = X.shape
    K = n_components
    means = farthest_point_init(X, K, rng) if init_means is None else np.array(init_means, dtype=np.float64)
    data_cov = np.cov(X, rowvar=False, bias=True).reshape(D, D) + reg * np.eye(D)
    covs = np.repeat(data_cov[None], K, axis=0)
    weights = np.full(K, 1.0 / K)

    log_likelihoods: list[float] = []
    for _ in range(n_iter):
        resp, ll = e_step(X, weights, means, covs)
        log_likelihoods.append(ll)
        if len(log_likelihoods) > 1 and ll - log_likelihoods[-2] < tol:
            break  # converged (EM guarantees the difference is >= 0 up to roundoff)
        weights, means, covs = m_step(X, resp, reg)
    return weights, means, covs, log_likelihoods
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost per iteration: O(N K D^2) for the log-densities and the covariances, plus O(K D^3) for the
#   Cholesky factors. Memory O(N K) for the responsibilities.
# * Why the log-likelihood never decreases: for any q(z), log p(x) >= E_q[log p(x, z)] - E_q[log q(z)]
#   (the ELBO / negative free energy). The E-step sets q = p(z | x), making the bound tight; the
#   M-step maximizes the bound over the parameters. So log p(x) can only go up. A decrease means a
#   bug (typically in the M-step or in the log-sum-exp). The reg * I ridge changes the M-step
#   slightly, so tiny decreases of order reg are possible in principle; they are far below the
#   tolerance used in the tests.
# * Why log space: log N(x | k) is often -1000 for far-away points; exp underflows to 0 for every
#   component and resp = 0 / 0 = nan. Shifting by the row max keeps the largest term at exp(0) = 1.
# * Singularities: the likelihood is unbounded -- a component can shrink onto a single point
#   (variance -> 0, density -> infinity). The ridge reg * I (sklearn's reg_covar) prevents this.
#   A "dead" component (N_k -> 0) gives 0/0 in the M-step; practical fixes are re-initializing it
#   or adding a tiny constant to N_k.
# * Local optima: EM only finds a local maximum. Initialization matters: k-means++ / farthest point,
#   several restarts keeping the best log-likelihood. Farthest-point is sensitive to outliers
#   (k-means++ samples proportionally to d^2 instead of taking the argmax).
# * The fitted components come back in an arbitrary order (label switching): compare up to
#   permutation, as the tests do.
# Follow-ups
#   - "Relation to k-means?": k-means is the limit of EM with shared isotropic covariance s^2 I as
#     s -> 0: the responsibilities become hard one-hot assignments.
#   - "How to choose K?": BIC / AIC on held-out likelihood, or a Dirichlet-process mixture.
#   - "GMMs for OoD detection?": fit a GMM (or class-conditional Gaussians, as in the Mahalanobis
#     detector) on in-distribution features; score test points by -log p(x). Low density => OoD.
#   - "Diagonal covariances?": O(N K D) per iteration instead of O(N K D^2); common in high D.
# Related: np19 (Gaussian log-density), np02 (log-sum-exp).
# <<< HIDE
