"""un08 · Split Conformal Classification (LAC and APS)  (medium · 30 min)

Skills: order statistics, finite-sample correction, score matrices (NumPy)     Similar: Angelopoulos & Bates 2021
Why it matters: conformal prediction is the distribution-free answer to "give me a guarantee",
which safety and evaluation teams love, and a crisp live-coding task: an off-by-one in the
quantile breaks the guarantee, and the follow-ups (exchangeability, marginal vs conditional
coverage, empty sets) separate people who have used it from people who have read about it.

Problem
-------
NumPy. probs (n, C) are a classifier's softmax outputs, labels (n,) in {0, ..., C-1}.
A score matrix S (n, C) holds s(x_i, y) for every candidate label y; larger = less conforming.
The prediction set of x is {y : s(x, y) <= qhat}.

  * conformal_quantile(scores, alpha) -> float
        For n calibration scores, let k = ceil((n + 1) * (1 - alpha)). Return the k-th smallest
        score (1-indexed), i.e. the empirical quantile at level k / n with the "inverted CDF"
        definition. If k > n return np.inf (too few calibration points: the set must be everything).
  * lac_score_matrix(probs) -> (n, C)
        LAC ("least ambiguous" classifier) score: s(x, y) = 1 - p_y(x).
  * aps_score_matrix(probs) -> (n, C)
        APS (adaptive prediction sets), non-randomized: the probability mass of the classes ranked
        at or above y, s(x, y) = sum_{j : p_j > p_y} p_j + p_y. A class tied with y does not count as
        ranked above it, so tied classes get equal scores.
  * split_conformal(cal_probs, cal_labels, test_probs, alpha, method="lac") -> (sets, qhat)
        method in {"lac", "aps"} (anything else: ValueError). Calibration scores are the score
        matrix entries at the true labels; qhat = conformal_quantile(those, alpha);
        sets = test score matrix <= qhat, a bool array (m, C).
        Do not force non-empty sets: an empty LAC set is legitimate output (it says "this input
        looks like none of the classes"). Non-randomized APS is empty only if p_max > qhat.

Guarantee: if calibration and test points are exchangeable, P(y_test in set) >= 1 - alpha,
marginally (on average over calibration draws and test points), for any model.

Examples
--------
    conformal_quantile(np.arange(1., 11.), 0.2)  -> 9.0     (k = ceil(11 * 0.8) = 9)
    conformal_quantile(np.arange(1., 6.), 0.1)   -> inf     (k = ceil(6 * 0.9) = 6 > 5)
    aps_score_matrix(np.array([[0.4, 0.4, 0.2]])) -> [[0.4, 0.4, 1.0]]
    lac_score_matrix(np.array([[0.7, 0.2, 0.1]])) -> [[0.3, 0.8, 0.9]]

Aim for
-------
Vectorized score matrices; say the quantile formula and why the +1 is there before coding.
"""

from __future__ import annotations

import math

import numpy as np


def conformal_quantile(scores: np.ndarray, alpha: float) -> float:
    # TODO: your code here
    raise NotImplementedError


def lac_score_matrix(probs: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def aps_score_matrix(probs: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def split_conformal(
    cal_probs: np.ndarray, cal_labels: np.ndarray, test_probs: np.ndarray, alpha: float, method: str = "lac"
) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError
