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
        APS (adaptive prediction sets), non-randomised: the probability mass of the classes ranked
        at or above y, s(x, y) = sum_{j : p_j > p_y} p_j + p_y. A class tied with y does not count as
        ranked above it, so tied classes get equal scores.
  * split_conformal(cal_probs, cal_labels, test_probs, alpha, method="lac") -> (sets, qhat)
        method in {"lac", "aps"} (anything else: ValueError). Calibration scores are the score
        matrix entries at the true labels; qhat = conformal_quantile(those, alpha);
        sets = test score matrix <= qhat, a bool array (m, C).
        Do not force non-empty sets: an empty LAC set is legitimate output (it says "this input
        looks like none of the classes"). Non-randomised APS is empty only if p_max > qhat.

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
Vectorised score matrices; say the quantile formula and why the +1 is there before coding.
"""

from __future__ import annotations

import math

import numpy as np

# >>> HIDE
HINTS = [
    "conformal_quantile: k = math.ceil((n + 1) * (1 - alpha)); if k > n return np.inf; otherwise "
    "np.sort(scores)[k - 1]. (np.partition avoids the full sort.)",
    "Watch out: np.quantile(scores, k / n, method='higher') returns the (k+1)-th smallest when k < n, "
    "because numpy's 'higher' uses the virtual index q * (n - 1). method='inverted_cdf' gives the k-th.",
    "APS with the tie rule: broadcast p[:, None, :] > p[:, :, None] to get, for every (sample, y, j), "
    "whether class j is ranked above y; multiply by p[:, None, :] and sum over j, then add p.",
    "split_conformal: cal_scores = score_fn(cal_probs)[np.arange(n), cal_labels]; "
    "sets = score_fn(test_probs) <= qhat.",
]
# <<< HIDE


def conformal_quantile(scores: np.ndarray, alpha: float) -> float:
    # >>> SOLUTION
    scores = np.asarray(scores, dtype=float)
    n = scores.size
    k = math.ceil((n + 1) * (1 - alpha))  # the +1 accounts for the test point itself
    if k > n:
        return float("inf")
    return float(np.partition(scores, k - 1)[k - 1])  # k-th smallest, O(n)
    # <<< SOLUTION


def lac_score_matrix(probs: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return 1.0 - np.asarray(probs, dtype=float)
    # <<< SOLUTION


def aps_score_matrix(probs: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    p = np.asarray(probs, dtype=float)
    above = p[:, None, :] > p[:, :, None]  # [i, y, j]: is class j ranked strictly above y?
    return (above * p[:, None, :]).sum(axis=-1) + p  # mass strictly above y, plus y's own mass
    # <<< SOLUTION


def split_conformal(
    cal_probs: np.ndarray, cal_labels: np.ndarray, test_probs: np.ndarray, alpha: float, method: str = "lac"
) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    score_fns = {"lac": lac_score_matrix, "aps": aps_score_matrix}
    if method not in score_fns:
        raise ValueError(f"unknown method {method!r}")
    score_fn = score_fns[method]
    cal_labels = np.asarray(cal_labels)
    cal_scores = score_fn(cal_probs)[np.arange(cal_labels.size), cal_labels]  # true-label scores
    qhat = conformal_quantile(cal_scores, alpha)
    return score_fn(test_probs) <= qhat, qhat
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(n) for the quantile with np.partition (O(n log n) with a sort); LAC O(m C); APS as
#   written O(m C^2) time and memory. For large C (ImageNet, vocabularies) use sort + cumsum per row,
#   O(C log C), and handle ties explicitly (a plain cumsum gives tied classes different scores,
#   which is still valid, since sets are {s <= qhat} for the same score, but order-dependent).
# * Why k = ceil((n+1)(1-alpha)): by exchangeability the test score is equally likely to fall in any
#   of the n + 1 rank positions among calibration + test scores, so P(s_test <= k-th smallest
#   calibration score) >= k / (n + 1) >= 1 - alpha. With continuous scores (no ties) coverage is also
#   at most 1 - alpha + 1 / (n + 1): conformal is not only valid but tight.
# * The np.quantile trap: Angelopoulos & Bates' popular snippet uses
#   np.quantile(scores, ceil((n+1)(1-alpha))/n, method="higher"). numpy's "higher" rounds the virtual
#   index q (n - 1) up, which for k < n selects the (k+1)-th smallest: still valid, slightly
#   conservative, not the textbook order statistic. method="inverted_cdf" gives the k-th exactly.
# * Conditions and scope (say these unprompted):
#     - exchangeability of calibration and test data (i.i.d. is sufficient); breaks under distribution
#       shift, and for time series; weighted conformal (Tibshirani et al. 2019) handles known covariate
#       shift, adaptive conformal inference (Gibbs & Candes 2021) handles drift online.
#     - coverage is MARGINAL over x (and over the calibration draw), not conditional: a method can
#       over-cover easy inputs and under-cover a hard subgroup and still be "valid". Group-conditional
#       (Mondrian) conformal calibrates per group; exact conditional coverage is impossible without
#       assumptions (Vovk 2012; Foygel Barber et al. 2021).
#     - the guarantee holds for ANY model; a bad model just gets large sets. Set size is the utility
#       metric; conditional coverage diagnostics (per class, per set size) are the quality metric.
# * LAC vs APS: LAC gives the smallest average sets (it is optimal for that objective, Sadinle et al.
#   2019) but under-covers hard inputs and can return empty sets. APS adapts set size to difficulty
#   and approximates conditional coverage better, at the cost of bigger sets. Randomised APS
#   (s = mass above + U * p_y, U ~ U(0, 1)) makes coverage exactly 1 - alpha in expectation and shrinks
#   sets; RAPS (Angelopoulos et al. 2021) adds a penalty on large ranks to avoid long tails.
# * Follow-ups:
#     - "Guarantee for the loss instead of coverage?" Conformal risk control (Angelopoulos et al. 2022)
#       and Learn-then-Test.
#     - "Regression?" Absolute-residual score gives mu(x) +- qhat; CQR (Romano et al. 2019) conformalises
#       quantile regression for adaptive widths; multi-step rollouts are un09.
#     - "LLMs?" Conformal sets over sampled answers (conformal language modelling), or abstention with
#       a guaranteed error rate via conformal risk control on a confidence score.
# * Related: un09 (conformal for rollouts), un10 (statistics of evaluation), un11 (selective prediction).
# <<< HIDE
