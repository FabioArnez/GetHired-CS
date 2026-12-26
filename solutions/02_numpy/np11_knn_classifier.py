"""np11 · k-Nearest-Neighbours Classifier  (easy · 20 min)

Skills: distance matrix, argpartition, vectorised vote with a tie rule     Similar: sklearn KNeighborsClassifier
Why it matters: a quick end-to-end "implement a classifier in NumPy" question that combines
three idioms (distance matrix, top-k, counting per row). It is also the backbone of k-NN
out-of-distribution scores on embeddings (distance to the k-th neighbour).

Problem
-------
Training points X_train (N, d) with integer labels y_train (N,) (non-negative, not
necessarily 0..C-1 without gaps); query points X_test (M, d). Implement

    pairwise_sq_dists(A, B) -> (len(A), len(B)) squared Euclidean distances, no loops.

    majority_vote(neighbour_labels, n_classes) -> (M,)
        neighbour_labels is an (M, k) int array with values in [0, n_classes). For each row,
        return the most frequent label; if several labels tie, return the SMALLEST of them.

    knn_predict(X_train, y_train, X_test, k) -> (M,) int
        For each query take the k training points with the smallest distance (1 <= k <= N) and
        return majority_vote of their labels. Distance ties between training points do not
        occur in the tests.

Examples
--------
    majority_vote(np.array([[2, 1, 2], [3, 1, 1], [0, 4, 4], [5, 1, 3]]), 6)  -> [2, 1, 4, 1]
    X_train = np.array([[0.], [1.], [3.], [4.]]);  y_train = np.array([5, 2, 2, 5])
    knn_predict(X_train, y_train, np.array([[0.4], [2.9]]), k=1)   -> [5, 2]
    knn_predict(X_train, y_train, np.array([[0.4]]), k=2)          -> [2]   (one vote each for 5 and 2)
    knn_predict(X_train, y_train, np.array([[2.1]]), k=4)          -> [2]   (two votes each for 2 and 5)

Aim for
-------
No Python loops over queries or neighbours. O(M N d) for distances, O(M N) for selecting
neighbours with argpartition, O(M (k + C)) for the vote.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Distances: the ||a||^2 + ||b||^2 - 2 a.b trick from np01 gives the (M, N) matrix in one matmul.",
    "Neighbours: np.argpartition(D2, k - 1, axis=1)[:, :k] are the column indices of the k "
    "smallest distances per row (order does not matter for a vote); y_train[those] is (M, k).",
    "Vote: counts = np.zeros((M, C), int); np.add.at(counts, (np.arange(M)[:, None], labels), 1). "
    "counts.argmax(axis=1) returns the FIRST maximum, i.e. the smallest label among ties.",
]
# <<< HIDE


def pairwise_sq_dists(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    D2 = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(D2, 0.0)
    # <<< SOLUTION


def majority_vote(neighbour_labels: np.ndarray, n_classes: int) -> np.ndarray:
    # >>> SOLUTION
    M = neighbour_labels.shape[0]
    counts = np.zeros((M, n_classes), dtype=np.int64)
    rows = np.arange(M)[:, None]  # (M, 1) broadcasts against (M, k)
    np.add.at(counts, (rows, neighbour_labels), 1)  # unbuffered: repeated labels accumulate
    return counts.argmax(axis=1)  # argmax returns the first (= smallest) label among ties
    # <<< SOLUTION


def knn_predict(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, k: int) -> np.ndarray:
    # >>> SOLUTION
    D2 = pairwise_sq_dists(X_test, X_train)  # (M, N)
    nn = np.argpartition(D2, k - 1, axis=1)[:, :k]  # (M, k) indices of the k nearest, unordered
    return majority_vote(y_train[nn], int(y_train.max()) + 1)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: distances O(M N d) time and O(M N) memory (chunk the queries if M N is large);
#   argpartition O(M N); vote O(M (k + C)). No training cost at all: k-NN is "lazy".
# Tie rules (always state them): vote ties -> smallest label here; other common choices are
#   the label of the single nearest neighbour among the tied classes, or distance-weighted
#   votes (weights 1 / d), which make exact ties unlikely. For binary problems pick an odd k.
# Pitfalls:
#   * counts[rows, labels] += 1 is buffered: repeated labels in a row count once. Use np.add.at,
#     or the one-hot sum (labels[..., None] == np.arange(C)).sum(axis=1).
#   * np.bincount works on 1-D arrays only; for a per-row count, offset the labels:
#     np.bincount((labels + C * np.arange(M)[:, None]).ravel(), minlength=M * C).reshape(M, C).
#   * Predicting on the training set with k = 1 gives 100% accuracy (each point is its own
#     neighbour): evaluate on held-out data or exclude self-matches.
#   * Features on different scales: standardise first, or the largest feature decides alone.
# Follow-ups:
#   * Large N: exact search is O(N) per query; use KD-trees (low d), or approximate methods
#     (HNSW graphs, IVF / product quantisation as in FAISS) for embeddings.
#   * Curse of dimensionality: in high d, distances concentrate (nearest and farthest become
#     similar), which is why k-NN on raw pixels is poor but works on learned embeddings.
#   * k-NN OoD detection (Sun et al., 2022): the distance to the k-th nearest training
#     embedding (after L2 normalisation) is a strong, assumption-free OoD score.
#   * Regression: average the neighbours' targets instead of voting.
# Related: np01 (distances), np04 (top-k with argpartition), np09 (k-means).
# <<< HIDE
