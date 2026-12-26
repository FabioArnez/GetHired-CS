"""np23 · Matrix Inversion with Gauss–Jordan and Partial Pivoting  (medium · 30 min)

Skills: partial pivoting, Gauss–Jordan, LU, triangular solves, numerical singularity    Similar: np.linalg.inv/solve/det
Why it matters: this comes up as a quick quiz question (a Glassdoor report of a Google DeepMind
research-scientist intern quiz lists "how do you invert a matrix efficiently?" next to the cost of
linear-algebra operations; the expected answer is "factorise with LU / Cholesky and solve, don't
form the inverse") and as live coding (one Glassdoor report from a robotics start-up, Skild AI,
describes inverting a matrix in place on CoderPad, then discussing time and space complexity).
The same machinery sits behind Gaussian log-likelihoods, Kalman filters and Newton steps.

Problem
-------
All inputs A are square, real and array-like with shape (n, n), n >= 1. Convert them to float64
(integer inputs must work) and never modify the caller's arrays. Do NOT call np.linalg.inv, solve,
det, slogdet, pinv or lstsq (the tests switch them off).

Pivoting and singularity (the same rule in `invert` and `lu`). At elimination step k, the pivot is
the entry of largest absolute value in column k, rows k..n-1, of the partially reduced matrix; swap
its row into row k ("partial pivoting"). If that largest |entry| is <= pivot_tolerance(A) (given,
computed once on the ORIGINAL A):

    pivot_tolerance(A) = n * eps * max_ij |A_ij|          (eps = 2.2e-16 for float64)

then A is numerically singular: raise SingularMatrixError (given; a ValueError) with a message that
says so. The rule is relative to the scale of A: 1e-20 * I is perfectly invertible, while
1e20 * [[1, 2, 3], [4, 5, 6], [7, 8, 9]] is still singular.

  * invert(A) -> (n, n) array
        Gauss–Jordan on the augmented matrix M = [A | I] of shape (n, 2n). For each column k: pick
        the pivot and swap it into row k, divide row k by the pivot (so the pivot becomes 1), then
        subtract multiples of row k from EVERY other row (above and below) so that column k becomes
        the k-th column of I. At the end M = [I | A^{-1}].
  * lu(A) -> (P, L, U)
        LU factorisation with partial pivoting, P @ A == L @ U, where P is an (n, n) permutation
        matrix (0/1 entries), L is unit lower triangular (ones on the diagonal; pivoting guarantees
        |L_ij| <= 1) and U is upper triangular. Same pivot choice and singularity rule as invert.
        (scipy.linalg.lu uses the transposed convention A = P L U.)
  * solve(A, b) -> x
        Solve A x = b via lu(A): forward substitution for L y = P b, then back substitution for
        U x = y. b has shape (n,) or (n, k) (k right-hand sides) and x has the same shape as b.
        solve must not call invert. Singular A raises SingularMatrixError (it comes from lu).
  * det(A) -> float
        det(A) = sign(P) * prod(diag(U)), where sign(P) = (-1)^(number of row swaps) is the parity
        of the permutation. Return 0.0 if lu raises SingularMatrixError.

Examples
--------
    invert(np.array([[2, 1], [1, 1]]))          ->  [[ 1., -1.], [-1.,  2.]]    (integer input)
    invert(np.array([[0., 1.], [1., 0.]]))      ->  [[0., 1.], [1., 0.]]        (zero pivot: swap)
    invert(np.array([[1e-20, 1.], [1., 1.]]))   ->  [[-1., 1.], [1., -1e-20]]   (tiny pivot: swap too)
    invert(np.array([[1., 2.], [2., 4.]]))      ->  raises SingularMatrixError
    P, L, U = lu(np.array([[1., 2.], [3., 4.]]))
        P = [[0, 1], [1, 0]]    L = [[1, 0], [1/3, 1]]    U = [[3, 4], [0, 2/3]]
    solve(np.array([[2., 1.], [1., 3.]]), np.array([3., 5.]))   ->  [0.8, 1.4]
    det(np.array([[0., 1.], [1., 0.]]))         ->  -1.0
    det(np.array([[1., 2.], [2., 4.]]))         ->  0.0

Aim for
-------
O(n^3) time: one Python loop over the n pivot columns, and inside it only vectorised row
operations (a row swap and an outer-product update); triangular solves loop over rows and are
vectorised over the k right-hand sides. Say out loud why you pivot, what "singular" means in
floating point, and why solve beats invert.
"""

from __future__ import annotations

import numpy as np


class SingularMatrixError(np.linalg.LinAlgError):
    """Raised when a pivot column is numerically zero (see pivot_tolerance)."""


def pivot_tolerance(A: np.ndarray) -> float:
    """n * eps * max|A_ij|: a pivot at or below this is treated as zero (relative to A's scale)."""
    A = np.asarray(A, dtype=np.float64)
    return A.shape[0] * np.finfo(np.float64).eps * float(np.abs(A).max())


# >>> HIDE
HINTS = [
    "Work on a float64 copy. In [[0, 1], [1, 0]] the first pivot is 0, and in [[1e-20, 1], [1, 1]] it is "
    "tiny: dividing by it multiplies rounding errors by 1e20. Partial pivoting fixes both: before "
    "eliminating column k, swap in the row (at or below k) whose |entry| in column k is largest.",
    "Gauss–Jordan step k on M = np.hstack([A, np.eye(n)]): p = k + argmax |M[k:, k]|; swap with "
    "M[[k, p]] = M[[p, k]] (NOT M[k], M[p] = M[p], M[k]: those are views, so one row gets duplicated); "
    "M[k] /= M[k, k]; then clear column k in all other rows at once: f = M[:, k].copy(); f[k] = 0; "
    "M -= np.outer(f, M[k]). The answer is M[:, n:].",
    "lu: the same loop on U = A.copy(), but only eliminate BELOW the pivot and keep the multipliers: "
    "L[k+1:, k] = U[k+1:, k] / U[k, k]; U[k+1:, k:] -= np.outer(L[k+1:, k], U[k, k:]). When you swap rows "
    "k and p of U, also swap the multipliers already stored in L[k, :k] and L[p, :k], and swap perm[k], "
    "perm[p] in a vector perm = arange(n). Finally P = np.eye(n)[perm].",
    "solve: c = P @ b; forward substitution y[i] = c[i] - L[i, :i] @ y[:i] for i = 0..n-1; back substitution "
    "x[i] = (y[i] - U[i, i+1:] @ x[i+1:]) / U[i, i] for i = n-1..0. det: prod(diag(U)) times the sign of "
    "perm = P.argmax(axis=1); get the sign by sorting perm with swaps and counting them.",
]


def _forward_substitution(L: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Solve L y = c for unit lower-triangular L; c is (n,) or (n, k)."""
    y = np.zeros_like(c)
    for i in range(L.shape[0]):
        y[i] = c[i] - L[i, :i] @ y[:i]  # L[i, i] == 1: no division
    return y


def _back_substitution(U: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Solve U x = y for upper-triangular U with a non-zero diagonal; y is (n,) or (n, k)."""
    n = U.shape[0]
    x = np.zeros_like(y)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - U[i, i + 1 :] @ x[i + 1 :]) / U[i, i]
    return x


def _permutation_sign(perm: np.ndarray) -> float:
    """(-1)^(number of transpositions): sort perm in place with swaps and count them."""
    perm = list(perm)
    sign = 1.0
    for i in range(len(perm)):
        while perm[i] != i:  # put value perm[i] into its home slot; each swap fixes one element
            j = perm[i]
            perm[i], perm[j] = perm[j], perm[i]
            sign = -sign
    return sign


# <<< HIDE


def invert(A: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    A = np.asarray(A, dtype=np.float64)
    n = A.shape[0]
    tol = pivot_tolerance(A)
    M = np.hstack([A, np.eye(n)])  # [A | I], a new array: the caller's A is untouched
    for k in range(n):
        # Partial pivoting: the largest |entry| of column k at or below the diagonal. Rows above k
        # are already finished pivot rows and must not be picked again.
        p = k + int(np.argmax(np.abs(M[k:, k])))
        if abs(M[p, k]) <= tol:
            raise SingularMatrixError(f"matrix is numerically singular: no pivot in column {k} above tol={tol:.3g}")
        if p != k:
            M[[k, p]] = M[[p, k]]  # fancy indexing copies the RHS, so this really swaps
        M[k] /= M[k, k]  # pivot becomes exactly 1
        # Eliminate column k from every other row in one rank-1 update. f is copied first because
        # M[:, k] changes during the update; f[k] = 0 leaves the pivot row alone.
        f = M[:, k].copy()
        f[k] = 0.0
        M -= np.outer(f, M[k])
    return M[:, n:]
    # <<< SOLUTION


def lu(A: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    A = np.asarray(A, dtype=np.float64)
    n = A.shape[0]
    tol = pivot_tolerance(A)
    U = A.copy()  # np.asarray alone would alias a float64 input: always copy before in-place work
    L = np.eye(n)
    perm = np.arange(n)  # row i of P @ A is row perm[i] of A
    for k in range(n):
        p = k + int(np.argmax(np.abs(U[k:, k])))
        if abs(U[p, k]) <= tol:
            raise SingularMatrixError(f"matrix is numerically singular: no pivot in column {k} above tol={tol:.3g}")
        if p != k:
            U[[k, p]] = U[[p, k]]
            L[[k, p], :k] = L[[p, k], :k]  # multipliers already computed belong to the rows: swap them too
            perm[[k, p]] = perm[[p, k]]
        L[k + 1 :, k] = U[k + 1 :, k] / U[k, k]  # |multiplier| <= 1 because U[k, k] is the largest
        U[k + 1 :, k:] -= np.outer(L[k + 1 :, k], U[k, k:])
        U[k + 1 :, k] = 0.0  # exactly zero instead of rounding residue
    P = np.eye(n)[perm]
    return P, L, U
    # <<< SOLUTION


def solve(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    P, L, U = lu(A)  # O(n^3) once; each right-hand side then costs O(n^2)
    b = np.asarray(b, dtype=np.float64)
    y = _forward_substitution(L, P @ b)  # L y = P b  (P @ b is a new array: b is untouched)
    return _back_substitution(U, y)  # U x = y
    # <<< SOLUTION


def det(A: np.ndarray) -> float:
    # >>> SOLUTION
    try:
        P, L, U = lu(A)
    except SingularMatrixError:
        return 0.0
    # det(P) det(A) = det(L) det(U) = 1 * prod(diag(U)), and det(P) = det(P)^{-1} = +-1.
    perm = P.argmax(axis=1)
    return _permutation_sign(perm) * float(np.prod(np.diag(U)))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity (count multiply-adds; 1 multiply-add = 2 flops).
#   * LU with partial pivoting: sum_k (n - k)^2 ~ n^3 / 3 multiply-adds, O(n^2) memory (in place in
#     LAPACK: L and U overwrite A, plus an O(n) pivot vector). Each extra solve: ~n^2.
#   * Inverse: ~n^3 multiply-adds, i.e. about 3x an LU. The augmented [A | I] version as written
#     here does ~2x that again because it keeps updating the zeros of I, and it needs n^2 extra
#     memory. Cholesky (SPD only): ~n^3 / 6.
#   * All O(n^3). Asymptotically inversion is as hard as matrix multiplication (Strassen ~n^2.81),
#     but no one uses that in practice for numerical work.
#
# In place, O(n) extra memory (the reported live-coding version). Once column k has been reduced
# to e_k it carries no information, so store column k of the growing inverse in its slot:
#     swaps = []
#     for k in range(n):
#         p = k + argmax |A[k:, k]|;  A[[k, p]] = A[[p, k]];  swaps.append(p)
#         piv = A[k, k];  f = A[:, k].copy();  f[k] = 0.0
#         A[:, k] = 0.0;  A[k, k] = 1.0      # column k now plays the role of I's column k
#         A[k] /= piv;    A -= np.outer(f, A[k])
#     for k in reversed(range(n)):          # row swaps of A = column swaps of A^{-1}
#         A[:, [k, swaps[k]]] = A[:, [swaps[k], k]]
# Space: O(n) (f and the swap list). Time: ~n^3 multiply-adds.
#
# Why solve instead of invert (the answer interviewers are fishing for):
#   * Cost: factorise once (n^3 / 3), then O(n^2) per right-hand side; inv(A) @ b costs ~3x more.
#   * Accuracy: GEPP + substitution is backward stable: the computed x solves (A + dA) x = b with
#     |dA| / |A| ~ eps (times a growth factor that is small in practice), so the residual |Ax - b| is
#     ~eps |A| |x| even when A is badly conditioned. inv(A) @ b is not: the tests show a residual of
#     ~1e-16 for solve vs ~1e-8 for inv-then-multiply on an 8 x 8 Hilbert matrix (cond ~1.5e10).
#   * Structure: the inverse of a sparse or banded matrix is dense; its factors often are not.
#   * In ML: never write inv(Sigma) in a Gaussian log-likelihood; use Cholesky + triangular solves
#     (np19), and lstsq / solve rather than inv(X^T X) for regression (np07).
#
# Condition number and backward stability.
#   * kappa(A) = |A| |A^{-1}| = sigma_max / sigma_min. Relative forward error <= kappa x relative
#     backward error, so you lose about log10(kappa) digits even with a perfect (backward stable)
#     algorithm. Stability is a property of the algorithm, conditioning of the problem.
#   * Why pivot: without it, [[1e-20, 1], [1, 1]] produces the multiplier 1e20 and the entry 1 - 1e20
#     rounds to -1e20, wiping out the information in the other row. Partial pivoting keeps every
#     |multiplier| <= 1, which bounds the element growth (worst case 2^(n-1), Wilkinson's example;
#     tiny in practice). Complete or rook pivoting bound it better at a higher cost.
#   * The pivot test here is a cheap heuristic. The rigorous rank test is the SVD: singular if
#     sigma_min <= n * eps * sigma_max (np.linalg.matrix_rank). GEPP can have no small pivot on a
#     nearly singular matrix (Kahan's matrix is the classic example).
#   * Never test singularity with det: det(0.1 * I_100) = 1e-100 but the matrix is perfectly
#     conditioned. det also over/underflows for large n: use slogdet = sum(log|u_ii|) and the sign.
#
# Cholesky for symmetric positive-definite A (covariances, kernels, Hessians at a minimum, A^T A):
# A = L L^T, half the cost of LU, no pivoting needed, and it fails exactly when A is not PD, which
# makes it the standard PD check. See np19 (Gaussian log-density and KL via Cholesky).
#
# Common bugs: M[k], M[p] = M[p], M[k] (views: duplicates a row); forgetting to swap the already
# computed part of L (then P @ A != L @ U); argmax over M[k:, k] without adding k; eliminating only
# below the pivot in Gauss–Jordan (that is just the forward half); comparing the pivot with 0 or
# with an absolute 1e-12 instead of a tolerance relative to |A|; np.asarray(A, float) followed by
# in-place edits, which silently overwrites the caller's float64 array.
#
# Follow-ups:
#   * "Special structure?" SPD -> Cholesky; tridiagonal -> Thomas algorithm O(n); orthogonal ->
#     A^T; triangular -> one substitution O(n^2); diagonal + low rank -> Woodbury identity.
#   * "Gradient of the inverse?" d(A^{-1}) = -A^{-1} (dA) A^{-1}; d log|det A| = tr(A^{-1} dA).
#   * "In PyTorch?" torch.linalg.solve, torch.linalg.lu_factor + lu_solve (factor once, reuse),
#     torch.linalg.cholesky + torch.cholesky_solve; all batched and differentiable.
#   * "Many solves with the same A?" Keep the factors (P, L, U) and only redo the O(n^2) substitutions.
# <<< HIDE
