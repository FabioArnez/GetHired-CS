"""np09 · k-Means with k-means++ Initialisation  (medium · 30 min)

Skills: vectorised assignment, np.add.at / bincount scatter, sampling with rng.choice     Similar: sklearn KMeans
Why it matters: the most common "implement a classic algorithm in NumPy" question. It tests
vectorisation (distances, grouped means), edge cases (empty clusters, convergence) and whether
you know why k-means++ beats random initialisation. Vector quantisation (VQ-VAE codebooks,
k-means on SSL features, product quantisation) is k-means underneath.

Problem
-------
X has shape (N, d), k is the number of clusters (1 <= k <= N), rng is a np.random.Generator.
Implement

    kmeans_pp_init(X, k, rng) -> (k, d) initial centres, all of them rows of X:
        pick the first centre uniformly at random; then repeatedly pick the next centre among
        the rows of X with probability proportional to D(x)^2, the squared distance from x to
        its NEAREST already-chosen centre. (If all D(x)^2 are 0, pick uniformly.)

    assign(X, C) -> (N,) int labels: index of the nearest centre (squared Euclidean distance;
        ties go to the smaller index, as np.argmin does). No Python loops.

    update_centres(X, labels, C_old) -> (k, d): centre j = mean of the points with label j.
        Empty-cluster rule: a cluster with no points keeps its previous centre C_old[j].
        No Python loop over points (a loop over the k clusters is acceptable; np.add.at or
        np.bincount avoid it).

    inertia(X, C, labels) -> float: sum over points of ||x_i - C[labels[i]]||^2.

    kmeans(X, k, rng, max_iter=100) -> (C, labels, inertia_value)
        Lloyd's algorithm: C = kmeans_pp_init(X, k, rng); then alternate labels = assign(X, C)
        and C = update_centres(X, labels, C) until the labels stop changing (or max_iter).
        Return the final centres, labels = assign(X, C), and inertia(X, C, labels).

Examples
--------
    X = np.array([[0., 0.], [0., 1.], [10., 0.], [10., 1.]])
    assign(X, np.array([[0., 0.5], [10., 0.5]]))                   -> [0, 0, 1, 1]
    update_centres(X, np.array([0, 0, 1, 1]), np.zeros((3, 2)))   -> [[0., 0.5], [10., 0.5], [0., 0.]]
                                                                       (cluster 2 empty: kept)
    inertia(X, np.array([[0., 0.5], [10., 0.5]]), np.array([0, 0, 1, 1]))  -> 1.0
    kmeans(X, 2, np.random.default_rng(0))   -> centres {(0, 0.5), (10, 0.5)} in some order, inertia 1.0

Aim for
-------
O(N k d) per iteration for assign, O(N d) for update_centres; no loops over points.
"""

from __future__ import annotations

import numpy as np


def kmeans_pp_init(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def assign(X: np.ndarray, C: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def update_centres(X: np.ndarray, labels: np.ndarray, C_old: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def inertia(X: np.ndarray, C: np.ndarray, labels: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def kmeans(
    X: np.ndarray, k: int, rng: np.random.Generator, max_iter: int = 100
) -> tuple[np.ndarray, np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError
