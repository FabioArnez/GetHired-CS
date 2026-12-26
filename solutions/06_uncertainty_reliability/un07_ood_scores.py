"""un07 · OoD Scores: MSP, Energy, Mahalanobis  (medium · 30 min)

Skills: stable logsumexp, tied Gaussians, Cholesky solves (NumPy)     Similar: MSP / energy / Mahalanobis baselines
Why it matters: the three post-hoc OoD baselines every detection paper compares against. An
interviewer for a safety or evaluation team expects you to write each in a few lines, get the
sign convention right, and explain what each one can and cannot see (logits vs features).

Problem
-------
NumPy. logits (N, C); features (N, D) from a penultimate layer; labels (N,) in {0, ..., K-1}.

  * msp(logits) -> (N,)
        Maximum softmax probability. Higher = more in-distribution. Stable for huge logits.
  * energy(logits, T=1.0) -> (N,)
        E(x) = -T * logsumexp(logits / T) over classes. LOWER energy = more in-distribution.
        Stable (use the max trick; no scipy).
  * fit_mahalanobis(features, labels, shrinkage=0.0) -> (means (K, D), cov (D, D))
        Class means mu_k, and ONE covariance shared by all classes: the pooled within-class
        covariance with the maximum-likelihood normalization,
            S = (1/N) sum_i (x_i - mu_{y_i}) (x_i - mu_{y_i})^T,
        then shrunk toward a scaled identity: cov = (1 - shrinkage) * S + shrinkage * (tr(S) / D) * I.
  * mahalanobis_score(features, means, cov) -> (M,)
        min over classes k of the squared distance (x - mu_k)^T cov^{-1} (x - mu_k).
        Higher = more OoD. Do not form cov^{-1}: use a Cholesky factor and linear solves.

Sign convention: an "OoD score" is higher for more anomalous inputs. From these functions the
OoD scores are -msp, +energy and +mahalanobis; feed them to un03's metrics with OoD = positive
(or negate them with ID = positive; AUROC is the same).

Examples
--------
    msp(np.array([[1000., 1000.]]))            -> [0.5]
    energy(np.array([[0., 0.]]))               -> [-log 2]  = [-0.6931]
    energy(logits + 5) == energy(logits) - 5,  but  msp(logits + 5) == msp(logits)
    with means = [[0, 0]] and cov = diag(4, 1):
        mahalanobis_score([[2, 0], [0, 2]], ...)  -> [1.0, 4.0]   (the same Euclidean distance)

Aim for
-------
No loops over samples; at most a loop over classes (a vectorized pairwise-distance form avoids it).
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "msp and energy both need a stable log-softmax / logsumexp: subtract the row max before exp. "
    "msp = exp(max - logsumexp) = 1 / sum(exp(z - max)).",
    "fit_mahalanobis: means[k] = features[labels == k].mean(0); centered = features - means[labels] "
    "(fancy indexing gives every sample its class mean); S = centered.T @ centered / N.",
    "mahalanobis: with cov = L L^T, (x - mu)^T cov^{-1} (x - mu) = ||L^{-1} (x - mu)||^2. "
    "np.linalg.solve(L, A.T).T whitens every row of A.",
    "Whiten features and means once (z = L^{-1} x, w_k = L^{-1} mu_k), then use "
    "||z - w_k||^2 = ||z||^2 - 2 z.w_k + ||w_k||^2 for all pairs at once, clip at 0, min over k.",
]
# <<< HIDE


def msp(logits: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    z = np.asarray(logits, dtype=float)
    z = z - z.max(axis=1, keepdims=True)  # largest exponent is exp(0) = 1
    return 1.0 / np.exp(z).sum(axis=1)  # softmax at the argmax = exp(0) / sum
    # <<< SOLUTION


def energy(logits: np.ndarray, T: float = 1.0) -> np.ndarray:
    # >>> SOLUTION
    z = np.asarray(logits, dtype=float) / T
    mx = z.max(axis=1)
    lse = mx + np.log(np.exp(z - mx[:, None]).sum(axis=1))
    return -T * lse
    # <<< SOLUTION


def fit_mahalanobis(
    features: np.ndarray, labels: np.ndarray, shrinkage: float = 0.0
) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    X = np.asarray(features, dtype=float)
    y = np.asarray(labels)
    n, d = X.shape
    k = int(y.max()) + 1
    means = np.stack([X[y == c].mean(axis=0) for c in range(k)])  # (K, D)
    centered = X - means[y]  # each sample minus its own class mean
    S = centered.T @ centered / n  # pooled (tied) covariance, MLE normalization
    cov = (1.0 - shrinkage) * S + shrinkage * (np.trace(S) / d) * np.eye(d)
    return means, cov
    # <<< SOLUTION


def mahalanobis_score(features: np.ndarray, means: np.ndarray, cov: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    L = np.linalg.cholesky(cov)  # cov = L L^T; fails loudly if cov is not positive definite
    Z = np.linalg.solve(L, np.asarray(features, dtype=float).T).T  # whitened features (M, D)
    W = np.linalg.solve(L, np.asarray(means, dtype=float).T).T  # whitened means (K, D)
    d2 = (Z**2).sum(1)[:, None] - 2.0 * Z @ W.T + (W**2).sum(1)[None, :]  # (M, K) squared distances
    return np.maximum(d2, 0.0).min(axis=1)  # clip round-off, nearest class
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: msp/energy O(N C). Mahalanobis: fit O(N D^2 + D^3); scoring O(D^3) once for the
#   Cholesky + O((M + K) D^2) for the solves + O(M K D) for the distances. (np.linalg.solve does not
#   exploit triangularity; scipy.linalg.solve_triangular would, in O(D^2) per right-hand side.)
# * Why not inv(cov): explicitly inverting is slower and less accurate than solving, and hides
#   ill-conditioning; Cholesky also certifies positive definiteness. With D > N - K the pooled
#   covariance is singular: that is what shrinkage (or Ledoit-Wolf's data-driven shrinkage) is for.
# * Energy vs MSP: softmax is invariant to adding a constant to all logits, so MSP throws away the
#   logit magnitude; -energy = T logsumexp(z / T) keeps it (it is, up to a constant, the log of the
#   unnormalized density p(x) of the classifier seen as an energy-based model). As T -> 0, energy ->
#   -max logit (the MaxLogit score); in practice T = 1.
# * Sign conventions are the classic source of an inverted AUROC. Write down "higher = OoD" and
#   convert every score to it before computing metrics (un03).
# * Logit-based vs feature-space detectors:
#     - MSP, energy, MaxLogit, ODIN, GEN see only the head's output: cheap, architecture-agnostic,
#       but blind to inputs that land in a confident region of logit space ("confidently wrong" far-OoD).
#     - Mahalanobis, kNN distance in normalized feature space (Sun et al. 2022), and density/entropy
#       estimates on latent representations (e.g. LaREx-style latent entropy) look at the geometry of
#       the representation: better on near-OoD and covariate shift that barely moves the logits, but
#       they assume a sensible feature geometry (Mahalanobis assumes class-conditional Gaussians with a
#       tied covariance; kNN assumes the metric is meaningful) and need the training features.
#     - Which layer? Penultimate is standard; earlier layers catch low-level shift (Lee et al. combine
#       layers). Relative Mahalanobis (Ren et al. 2021) subtracts a class-agnostic background distance
#       to remove the effect of "generic" directions and helps near-OoD.
# * Follow-ups:
#     - "Evaluate?" AUROC, AUPR-In/Out, FPR@95%TPR with ID positive (un03); report near- and far-OoD
#       separately, and the ID accuracy (a detector that hurts accuracy is not free).
#     - "Why a shared covariance?" Fewer parameters (one D x D matrix), LDA-style linear boundaries,
#       and stable estimates when classes are small. Per-class covariances = QDA, needs far more data.
#     - "Without labels?" Fit a single Gaussian (K = 1), or a GMM, or use kNN distances.
# * Related: un03 (metrics), un04 (MI as an OoD score), un13 (spectral view of features).
# <<< HIDE
