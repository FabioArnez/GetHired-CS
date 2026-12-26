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


def gather(X: np.ndarray, idx: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def topk(X: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def ranks(x: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def rows_without_nan(X: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def fill_nan_with_row_mean(X: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
