"""np05 · Einsum Drills  (medium · 20 min)

Skills: np.einsum subscripts, summed vs kept indices, ellipsis for batch dims     Similar: torch.einsum
Why it matters: einsum is the fastest way to write (and read) a tensor contraction during a live
interview, and attention, bilinear forms and batched products are all one-liners in it.
Interviewers also use it to check that you can reason about which axes are summed.

Problem
-------
Implement each function as ONE call to np.einsum (no @, no loops, no np.trace / np.diag):

    batched_matmul(A, B)        A (..., n, k), B (..., k, m) -> (..., n, m)
                                (same leading batch shape; use the ellipsis "...")
    trace(A)                    A (n, n) -> scalar,  sum_i A[i, i]
    diagonal(A)                 A (n, n) -> (n,),    A[i, i]
    outer(u, v)                 u (n,), v (m,) -> (n, m),  u[i] * v[j]
    bilinear(x, A, y)           x (B, n), A (n, m), y (B, m) -> (B,),  x[b]^T A y[b]
    attention_scores(q, k)      q (B, H, T, D), k (B, H, S, D) -> (B, H, T, S),
                                scores[b, h, t, s] = <q[b, h, t], k[b, h, s]>  (no 1/sqrt(D) scaling)
    row_sq_norms(X)             X (N, D) -> (N,),  sum_d X[i, d]^2

The rule to remember: an index that appears in the inputs but not after "->" is summed over;
an index that appears in several inputs and after "->" is matched (a batch index).

Examples
--------
    trace(np.array([[1., 2.], [3., 4.]]))            -> 5.0
    diagonal(np.array([[1., 2.], [3., 4.]]))         -> [1., 4.]
    outer(np.array([1., 2.]), np.array([3., 4., 5.])) -> [[3., 4., 5.], [6., 8., 10.]]
    row_sq_norms(np.array([[3., 4.], [1., 1.]]))      -> [25., 2.]
    bilinear(np.array([[1., 0.]]), np.eye(2), np.array([[2., 3.]]))  -> [2.]

Aim for
-------
One line each. Before writing a subscript, say which indices survive and which are summed.
"""

from __future__ import annotations

import numpy as np


def batched_matmul(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def trace(A: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def diagonal(A: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def outer(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def bilinear(x: np.ndarray, A: np.ndarray, y: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def attention_scores(q: np.ndarray, k: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def row_sq_norms(X: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
