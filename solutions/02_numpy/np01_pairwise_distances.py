"""np01 · Pairwise Distances Without Loops  (easy · 15 min)

Skills: broadcasting, the ||a - b||^2 expansion, one matmul for all pairs     Similar: scipy cdist
Why it matters: the classic "vectorize this double loop" warm-up of ML coding screens, and the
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

# >>> HIDE
HINTS = [
    "Expand the square: ||a - b||^2 = ||a||^2 + ||b||^2 - 2 <a, b>. Which of the three terms, "
    "computed for all pairs at once, is a matrix product?",
    "Squared row norms: (A * A).sum(axis=1) has shape (n,). Reshape to (n, 1) and B's to (1, m) "
    "so they broadcast against A @ B.T, which is (n, m).",
    "D2 = a2[:, None] + b2[None, :] - 2 * (A @ B.T), then np.maximum(D2, 0). Cosine: divide each "
    "row by its norm first (keepdims=True), then one matmul.",
]
# <<< HIDE


def sq_euclidean(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    a2 = (A * A).sum(axis=1)  # (n,)  squared norms of the rows of A
    b2 = (B * B).sum(axis=1)  # (m,)
    D2 = a2[:, None] + b2[None, :] - 2.0 * (A @ B.T)  # (n, 1) + (1, m) - (n, m) -> (n, m)
    # Cancellation: when a ~ b, two large nearly equal numbers are subtracted and the
    # result can be -1e-9 instead of 0. Distances are never negative, so clip.
    return np.maximum(D2, 0.0)
    # <<< SOLUTION


def euclidean(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.sqrt(sq_euclidean(A, B))  # safe: the clip guarantees no sqrt of a negative
    # <<< SOLUTION


def cosine_similarity(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    eps = 1e-12
    An = A / np.maximum(np.linalg.norm(A, axis=1, keepdims=True), eps)  # (n, d) unit rows
    Bn = B / np.maximum(np.linalg.norm(B, axis=1, keepdims=True), eps)  # (m, d)
    return An @ Bn.T  # (n, m); a zero row stays zero, so its similarities are 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n m d) time, dominated by the (n, d) @ (d, m) product, which runs in BLAS and
#   is much faster than any broadcast. Extra memory O(n m). The tempting one-liner
#   ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1) is correct but allocates an (n, m, d)
#   tensor: with n = m = 10^4 and d = 512 that is 400 GB in float64.
# Pitfalls:
#   * Forgetting the clip: euclidean(X, X) then has nan on the diagonal, typically when the
#     data have a large offset (norms ~ 1e6, differences ~ 1). Centering the data first (distances
#     are translation invariant) also reduces the cancellation.
#   * Float32: the cancellation error is ~1e-7 * ||a||^2, so tiny distances between large
#     vectors are very inaccurate. If you need exact small distances, compute them directly
#     for the candidate pairs.
#   * The gradient of sqrt at 0 is infinite: in autodiff code use sqrt(D2 + eps) or clamp.
#   * Cosine of a zero vector is undefined; state your convention (here 0).
# Follow-ups:
#   * "Memory is too big for n = m = 10^6?"  Process B in chunks, keep a running top-k per
#     row (argpartition, see np04) - this is what brute-force retrieval (e.g. FAISS Flat) does.
#   * "Mahalanobis distance?"  With Sigma = L L^T (Cholesky), whiten: a -> L^{-1} a, then use
#     the same code (np19).
#   * "RBF kernel matrix?"  np.exp(-sq_euclidean(A, B) / (2 * sigma^2)).
#   * "Cosine vs Euclidean?"  For unit vectors ||a - b||^2 = 2 - 2 cos(a, b): nearest neighbors
#     agree. That is why embeddings are often L2-normalized before retrieval.
# Related: np04 (top-k), np09 (k-means), np11 (k-NN).
# <<< HIDE
