"""np09 · k-Means with k-means++ Initialization  (medium · 30 min)

Skills: vectorized assignment, np.add.at / bincount scatter, sampling with rng.choice     Similar: sklearn KMeans
Why it matters: the most common "implement a classic algorithm in NumPy" question. It tests
vectorization (distances, grouped means), edge cases (empty clusters, convergence) and whether
you know why k-means++ beats random initialization. Vector quantization (VQ-VAE codebooks,
k-means on SSL features, product quantization) is k-means underneath.

Problem
-------
X has shape (N, d), k is the number of clusters (1 <= k <= N), rng is a np.random.Generator.
Implement

    kmeans_pp_init(X, k, rng) -> (k, d) initial centers, all of them rows of X:
        pick the first center uniformly at random; then repeatedly pick the next center among
        the rows of X with probability proportional to D(x)^2, the squared distance from x to
        its NEAREST already-chosen center. (If all D(x)^2 are 0, pick uniformly.)

    assign(X, C) -> (N,) int labels: index of the nearest center (squared Euclidean distance;
        ties go to the smaller index, as np.argmin does). No Python loops.

    update_centers(X, labels, C_old) -> (k, d): center j = mean of the points with label j.
        Empty-cluster rule: a cluster with no points keeps its previous center C_old[j].
        No Python loop over points (a loop over the k clusters is acceptable; np.add.at or
        np.bincount avoid it).

    inertia(X, C, labels) -> float: sum over points of ||x_i - C[labels[i]]||^2.

    kmeans(X, k, rng, max_iter=100) -> (C, labels, inertia_value)
        Lloyd's algorithm: C = kmeans_pp_init(X, k, rng); then alternate labels = assign(X, C)
        and C = update_centers(X, labels, C) until the labels stop changing (or max_iter).
        Return the final centers, labels = assign(X, C), and inertia(X, C, labels).

Examples
--------
    X = np.array([[0., 0.], [0., 1.], [10., 0.], [10., 1.]])
    assign(X, np.array([[0., 0.5], [10., 0.5]]))                   -> [0, 0, 1, 1]
    update_centers(X, np.array([0, 0, 1, 1]), np.zeros((3, 2)))   -> [[0., 0.5], [10., 0.5], [0., 0.]]
                                                                       (cluster 2 empty: kept)
    inertia(X, np.array([[0., 0.5], [10., 0.5]]), np.array([0, 0, 1, 1]))  -> 1.0
    kmeans(X, 2, np.random.default_rng(0))   -> centers {(0, 0.5), (10, 0.5)} in some order, inertia 1.0

Aim for
-------
O(N k d) per iteration for assign, O(N d) for update_centers; no loops over points.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "assign: build the (N, k) matrix of squared distances with the ||x||^2 + ||c||^2 - 2 x.c "
    "trick (np01) or with broadcasting ((X[:, None, :] - C[None]) ** 2).sum(-1), then argmin(axis=1).",
    "update_centers: counts = np.bincount(labels, minlength=k); sums = zeros((k, d)); "
    "np.add.at(sums, labels, X) adds each row of X into row labels[i] of sums (unbuffered, so "
    "repeated labels accumulate). Divide where counts > 0, keep C_old elsewhere.",
    "k-means++: keep d2 = squared distance of every point to its nearest chosen center; after "
    "choosing center c, update d2 = np.minimum(d2, ||X - c||^2). Next index: "
    "rng.choice(N, p=d2 / d2.sum()).",
]
# <<< HIDE


def kmeans_pp_init(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    N = X.shape[0]
    idx = [int(rng.integers(N))]  # first center: uniform
    d2 = ((X - X[idx[0]]) ** 2).sum(axis=1)  # (N,) squared distance to the nearest center so far
    for _ in range(1, k):  # loop over the k centers, not over the points
        total = d2.sum()
        p = d2 / total if total > 0 else np.full(N, 1.0 / N)  # already-chosen points have p = 0
        i = int(rng.choice(N, p=p))
        idx.append(i)
        d2 = np.minimum(d2, ((X - X[i]) ** 2).sum(axis=1))  # O(N d) incremental update
    return X[idx].copy()
    # <<< SOLUTION


def assign(X: np.ndarray, C: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    # (N, k) squared distances via the expansion; the clip is not needed for argmin.
    D2 = (X * X).sum(1)[:, None] + (C * C).sum(1)[None, :] - 2.0 * X @ C.T
    return np.argmin(D2, axis=1)
    # <<< SOLUTION


def update_centers(X: np.ndarray, labels: np.ndarray, C_old: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    k = C_old.shape[0]
    counts = np.bincount(labels, minlength=k)  # (k,) points per cluster
    sums = np.zeros_like(C_old, dtype=np.float64)
    np.add.at(sums, labels, X)  # sums[labels[i]] += X[i], repeated labels accumulate
    # sums[labels] += X would NOT accumulate: with buffered fancy assignment the last write wins.
    C = C_old.astype(np.float64).copy()
    nonempty = counts > 0
    C[nonempty] = sums[nonempty] / counts[nonempty, None]  # empty clusters keep C_old
    return C
    # <<< SOLUTION


def inertia(X: np.ndarray, C: np.ndarray, labels: np.ndarray) -> float:
    # >>> SOLUTION
    return float(((X - C[labels]) ** 2).sum())  # C[labels] is (N, d): each point's own center
    # <<< SOLUTION


def kmeans(
    X: np.ndarray, k: int, rng: np.random.Generator, max_iter: int = 100
) -> tuple[np.ndarray, np.ndarray, float]:
    # >>> SOLUTION
    C = kmeans_pp_init(X, k, rng)
    labels = assign(X, C)
    for _ in range(max_iter):
        C = update_centers(X, labels, C)
        new_labels = assign(X, C)
        if np.array_equal(new_labels, labels):  # no point moved: C is a fixed point
            break
        labels = new_labels
    labels = assign(X, C)
    return C, labels, inertia(X, C, labels)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why it converges: both steps can only decrease the inertia (assignment picks the nearest
#   center; the mean minimizes the sum of squared distances within a cluster), and there are
#   finitely many partitions, so Lloyd's algorithm stops in a finite number of steps. It
#   finds a LOCAL minimum; the global problem is NP-hard.
# k-means++ (Arthur & Vassilvitskii, 2007): D^2 sampling spreads the initial centers out and
#   gives an O(log k)-competitive expected inertia before any Lloyd step. Uniform random init
#   often puts two centers in one true cluster and none in another, and Lloyd rarely repairs
#   that. In practice also run several restarts (n_init) and keep the lowest inertia.
# Complexity: assign O(N k d) time and O(N k) memory; update O(N d); k-means++ O(N k d).
# Empty clusters: our rule (keep the old center) is simple and deterministic. sklearn instead
#   moves an empty center to the point that is farthest from its center, which usually helps.
#   Either is fine in an interview if you state it.
# Pitfalls:
#   * sums[labels] += X is buffered: for repeated labels only one addition survives. Use
#     np.add.at (unbuffered) or np.bincount(labels, weights=X[:, j]) per dimension, or the
#     one-hot matmul onehot(labels).T @ X (O(N k d), fine for small k).
#   * Comparing float centers for convergence with == can loop forever in rare cases; comparing
#     integer labels (or ||C_new - C|| < tol) is safe.
#   * Features on different scales dominate the distance: standardize first.
# Follow-ups:
#   * Choosing k: elbow on inertia, silhouette score, or BIC with a GMM (np20; k-means is the
#     zero-variance limit of EM for an isotropic GMM with hard assignments).
#   * Mini-batch k-means for large N; k-means on the GPU is the same code in torch.
#   * Vector quantization: VQ-VAE codebooks are updated with an EMA version of update_centers,
#     and dead codes are the "empty cluster" problem at scale.
# Related: np01 (distances), np11 (k-NN), np20 (GMM with EM).
# <<< HIDE
