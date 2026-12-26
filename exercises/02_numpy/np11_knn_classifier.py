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


def pairwise_sq_dists(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def majority_vote(neighbour_labels: np.ndarray, n_classes: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def knn_predict(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, k: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
