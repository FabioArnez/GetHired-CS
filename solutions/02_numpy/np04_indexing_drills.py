"""np04 · Indexing Drills: Gather, Top-k, Ranks  (medium · 20 min)

Skills: take_along_axis, argpartition, argsort of argsort, boolean masks     Similar: torch.gather / topk
Why it matters: "pick the logit of the true class", "top-k sampling", "rank-based metrics" and
"clean the NaNs" are small building blocks that appear inside bigger live-coding questions.
Fumbling the indexing costs minutes; knowing the idioms (and their shapes) saves them.

Problem
-------
X is a 2-D float array of shape (N, C) unless stated otherwise. Implement

    gather(X, idx)
        idx is an integer array of shape (N,) or (N, K).
        1-D idx: out[i] = X[i, idx[i]],        shape (N,)
        2-D idx: out[i, j] = X[i, idx[i, j]],  shape (N, K)

    topk(X, k) -> (values, indices), both (N, k)
        The k largest entries of each row, sorted in DESCENDING order, and their column
        indices, so that values == gather(X, indices). 1 <= k <= C. With ties, any valid
        choice of indices is accepted. Use np.argpartition: do not sort whole rows.

    ranks(x) -> int array shaped like x
        Ascending rank of each entry along the last axis: 0 for the smallest. Equal values
        are ranked by position (the earlier one gets the smaller rank).

    rows_without_nan(X) -> the rows of X that contain no NaN, in their original order (M, C).

    fill_nan_with_row_mean(X) -> a NEW array like X in which every NaN is replaced by the mean
        of the non-NaN entries of its row; a row that is entirely NaN becomes all zeros.
        X itself must not be modified.

Examples
--------
    X = np.array([[1., 5., 3.], [4., 0., 2.]])
    gather(X, np.array([1, 0]))           -> [5., 4.]
    gather(X, np.array([[2, 2], [1, 0]])) -> [[3., 3.], [0., 4.]]
    topk(X, 2)                            -> ([[5., 3.], [4., 2.]], [[1, 2], [0, 2]])
    ranks(np.array([30, 10, 20, 10]))     -> [3, 0, 2, 1]
    rows_without_nan(np.array([[1., np.nan], [2., 3.]]))       -> [[2., 3.]]
    fill_nan_with_row_mean(np.array([[1., np.nan, 3.], [np.nan] * 3]))
                                          -> [[1., 2., 3.], [0., 0., 0.]]

Aim for
-------
No Python loops. topk in O(N C) average time (argpartition) plus O(N k log k) to sort the k.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "gather: X[:, idx] is wrong (it gives every row indexed by every index). You need pairs "
    "(i, idx[i]): either X[np.arange(N), idx] or np.take_along_axis(X, idx, axis=1) with a 2-D idx.",
    "topk: np.argpartition(-X, k - 1, axis=1)[:, :k] holds the indices of the k largest entries, "
    "in no particular order. Gather their values, then argsort those k values (descending) and "
    "reorder both arrays with take_along_axis.",
    "ranks: order = argsort(x) lists positions from smallest to largest; the rank of position "
    "order[r] is r. Inverting a permutation = argsort again. Use kind='stable' for ties.",
    "NaNs: mask = np.isnan(X). Row means of the valid entries = np.where(mask, 0, X).sum(1) / "
    "max(count, 1); then np.where(mask, means[:, None], X) builds a new array.",
]
# <<< HIDE


def gather(X: np.ndarray, idx: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    if idx.ndim == 1:
        # take_along_axis needs idx with the same ndim as X: (N,) -> (N, 1) -> back to (N,)
        return np.take_along_axis(X, idx[:, None], axis=1)[:, 0]
    return np.take_along_axis(X, idx, axis=1)  # out[i, j] = X[i, idx[i, j]]
    # <<< SOLUTION


def topk(X: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    # argpartition puts the k smallest of -X (= k largest of X) in the first k slots, unordered.
    part = np.argpartition(-X, k - 1, axis=1)[:, :k]  # (N, k) column indices
    vals = np.take_along_axis(X, part, axis=1)  # (N, k) their values
    order = np.argsort(-vals, axis=1)  # sort only the k survivors, descending
    return np.take_along_axis(vals, order, axis=1), np.take_along_axis(part, order, axis=1)
    # <<< SOLUTION


def ranks(x: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    order = np.argsort(x, axis=-1, kind="stable")  # stable: equal values keep their position order
    return np.argsort(order, axis=-1)  # inverse permutation: rank of each position
    # <<< SOLUTION


def rows_without_nan(X: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    keep = ~np.isnan(X).any(axis=1)  # (N,) boolean: row has no NaN
    return X[keep]  # boolean indexing selects rows (and returns a copy)
    # <<< SOLUTION


def fill_nan_with_row_mean(X: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    mask = np.isnan(X)  # (N, C)
    count = (~mask).sum(axis=1)  # (N,) number of valid entries per row
    total = np.where(mask, 0.0, X).sum(axis=1)  # (N,) sum of valid entries
    means = total / np.maximum(count, 1)  # all-NaN row: 0 / 1 = 0 (no warning, no nan)
    return np.where(mask, means[:, None], X)  # np.where allocates a new array: X is untouched
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Basic vs advanced indexing (the root of most bugs here):
#   * X[i, j] with integer ARRAYS i, j of the same shape pairs them up element-wise:
#     X[np.arange(N), idx] -> (N,). X[:, idx] mixes a slice with an array: every row, every
#     index -> (N, len(idx)).
#   * Advanced (integer or boolean) indexing always returns a COPY; slicing returns a VIEW.
#     Assigning through advanced indexing (X[mask] = 0) does write into X.
# Complexity: gather O(N K); topk O(N C) average for argpartition (introselect) + O(N k log k);
#   ranks O(N C log C); NaN handling O(N C).
# Pitfalls:
#   * argpartition(X, k) (without the minus) gives the SMALLEST; and kth is k - 1 (0-based).
#     The first k entries are not sorted: a common silent bug when you need an ordered top-k.
#   * One argsort gives the ORDER (which position holds rank r), not the RANKS (which rank
#     position i has). They coincide only for special permutations, so small tests can fool you.
#   * np.argsort's default algorithm is not stable (NumPy may use a SIMD quicksort), so equal
#     values can come out in any order: use kind="stable" when ties matter.
#   * np.nanmean on an all-NaN row warns and returns nan; state and implement your rule.
#   * Y = X; Y[mask] = 0 modifies X as well (same object). Use np.where or X.copy().
# Follow-ups:
#   * Ranks with ties averaged (Spearman correlation, AUROC via Mann-Whitney U)? Average the
#     ordinal ranks within each group of equal values (np.unique(..., return_inverse=True) and
#     np.bincount).
#   * Faster ranks: r = np.empty_like(order); np.put_along_axis(r, order, np.arange(C), axis=-1)
#     inverts the permutation in O(C) instead of a second O(C log C) sort.
#   * Top-k / nucleus sampling for LLM decoding: topk, renormalise, sample (np18).
#   * AUROC for OoD detection = probability that a random positive scores above a random
#     negative = (sum of positive ranks - n_pos (n_pos - 1) / 2) / (n_pos n_neg), with 0-based ranks
#     computed over the pooled scores (ties averaged).
# Related: np03 (gather the true class), np11 (k-NN uses top-k), np16 (NMS sorts boxes).
# <<< HIDE
