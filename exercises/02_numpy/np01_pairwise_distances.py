"""np01 · Pairwise Distances Without Loops  (easy · 15 min)

Skills: broadcasting, the ||a - b||^2 expansion, one matmul for all pairs     Similar: scipy cdist
Why it matters: the classic "vectorise this double loop" warm-up of ML coding screens, and the
kernel inside k-NN, k-means, RBF kernels, contrastive losses and retrieval. Interviewers look
for the expansion trick, the memory argument, and whether you know about tiny negative values.

Problem
-------
Rows are points: A has shape (n, d), B has shape (m, d). Implement

    sq_euclidean(A, B)       -> D2 (n, m),   D2[i, j] = ||A[i] - B[j]||^2
    euclidean(A, B)          -> D  (n, m),   D[i, j]  = ||A[i] - B[j]||
    cosine_similarity(A, B)  -> S  (n, m),   S[i, j]  = <A[i], B[j]> / (||A[i]|| * ||B[j]||)

with no Python loops. Compute sq_euclidean from ||a||^2 + ||b||^2 - 2 <a, b> (a single matrix
product A @ B.T), not by building the (n, m, d) tensor of differences. Floating-point
cancellation can make the result slightly negative (about -1e-9): clip it at 0, so that
euclidean never takes the square root of a negative number.

In cosine_similarity, divide by max(norm, 1e-12) so that a zero vector has similarity 0 with
everything (instead of nan).

Examples
--------
    A = np.array([[0., 0.], [1., 1.]]);  B = np.array([[1., 0.], [0., 0.], [3., 4.]])
    sq_euclidean(A, B)   ->  [[1., 0., 25.],
                              [1., 2., 13.]]
    euclidean(A, B)      ->  [[1., 0., 5.],
                              [1., 1.4142, 3.6056]]
    cosine_similarity(np.array([[1., 0.], [0., 0.]]), np.array([[1., 1.], [0., 2.]]))
                         ->  [[0.7071, 0.],
                              [0.,     0.]]

Shapes
------
    A (n, d), B (m, d)  ->  (n, m)          n, m, d >= 1; float64 inputs.

Aim for
-------
O(n m d) time done by one matmul, O(n m) extra memory (the broadcast (n, m, d) difference
tensor is O(n m d) memory). Say the shape of every intermediate out loud.
"""

from __future__ import annotations

import numpy as np


def sq_euclidean(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def euclidean(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def cosine_similarity(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
