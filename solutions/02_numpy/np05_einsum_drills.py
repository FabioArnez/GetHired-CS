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

# >>> HIDE
HINTS = [
    "Write the formula with explicit indices first, e.g. C[b, i, j] = sum_k A[b, i, k] B[b, k, j]. "
    "The subscripts are then 'bik,bkj->bij': k is summed because it is missing on the right.",
    "Repeating an index inside ONE operand walks the diagonal: 'ii->i' is the diagonal, 'ii->' its sum.",
    "Ellipsis stands for any leading axes: '...nk,...km->...nm'. Bilinear form: 'bi,ij,bj->b'. "
    "Attention: 'bhtd,bhsd->bhts'. Squared norms: 'ij,ij->i'.",
]
# <<< HIDE


def batched_matmul(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("...nk,...km->...nm", A, B)  # k summed; batch axes (...) matched
    # <<< SOLUTION


def trace(A: np.ndarray) -> float:
    # >>> SOLUTION
    return float(np.einsum("ii->", A))  # repeated index = diagonal; nothing kept = summed
    # <<< SOLUTION


def diagonal(A: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("ii->i", A)  # repeated index kept on the output: the diagonal
    # <<< SOLUTION


def outer(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("i,j->ij", u, v)  # no shared index, nothing summed: all products
    # <<< SOLUTION


def bilinear(x: np.ndarray, A: np.ndarray, y: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("bi,ij,bj->b", x, A, y)  # i and j summed, b matched (batch)
    # <<< SOLUTION


def attention_scores(q: np.ndarray, k: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("bhtd,bhsd->bhts", q, k)  # d summed; = q @ k.swapaxes(-1, -2)
    # <<< SOLUTION


def row_sq_norms(X: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.einsum("ij,ij->i", X, X)  # element-wise product, summed over j; no (N, D) temporary
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Reading a subscript string:
#   * Output indices after "->" define the result's axes, in that order ('ij->ji' transposes).
#   * An index missing from the output is summed. An index shared by operands and kept in the
#     output is a batch index (element-wise matched, no sum).
#   * Without "->" (implicit mode) the output is the sorted list of indices that appear once:
#     'ij,jk' means 'ij,jk->ik'. Always write "->" in interviews: it is explicit and safer.
# Complexity: einsum computes the same number of multiply-adds as the explicit expression.
#   With THREE or more operands pass optimize=True (or use np.einsum_path) so that NumPy picks
#   a good contraction order and may dispatch to BLAS; for 'bi,ij,bj->b' the naive order builds
#   no big temporary, but e.g. 'ij,jk,kl->il' costs O(n^4) without optimisation vs O(n^3) with it.
#   For plain matmuls, @ is usually as fast or faster (it always calls BLAS).
# Pitfalls:
#   * diagonal via 'ii->i' returns a VIEW of A, and (unlike np.diagonal, which is read-only)
#     a writeable one: d = np.einsum('ii->i', A); d[:] = 0 silently zeroes A's diagonal.
#     Check with np.shares_memory(d, A); call .copy() if you plan to modify it.
#   * Integer inputs give integer outputs (overflow is silent). Cast to float first.
#   * A letter with two different sizes (3 and 4) raises, which is a useful shape check, but not
#     a complete one: a size of 1 is stretched, as in broadcasting. 'ik,kj->ij' with shapes
#     (2, 3) and (1, 4) runs and returns (2, 4), where @ raises. Only a letter repeated inside
#     ONE operand ('ii->i') needs exactly equal sizes. Assert the shapes if a 1 can slip in.
# Follow-ups:
#   * Attention output: np.einsum('bhts,bhsd->bhtd', weights, v). Multi-head projection with
#     W (H, D, Dh): np.einsum('btd,hdk->bhtk', x, W). (See np17 and ar02.)
#   * Batched trace: 'bii->b'. Frobenius inner product <A, B>: 'ij,ij->'.
#   * Gram matrix of a batch: 'bnd,bmd->bnm'. Quadratic form x^T A x per row: 'bi,ij,bj->b' with y = x.
#   * torch.einsum uses the same notation, so everything here transfers directly.
# Related: np01 (row norms), np17 (attention), np19 (quadratic forms in Gaussians).
# <<< HIDE
