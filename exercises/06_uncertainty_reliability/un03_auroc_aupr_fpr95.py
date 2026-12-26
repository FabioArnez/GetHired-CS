"""un03 · AUROC, AUPR and FPR@95%TPR from Scratch  (medium · 30 min)

Skills: sorting, cumulative counts, tie groups, trapezoid rule (NumPy)     Similar: sklearn.metrics
Why it matters: every OoD, failure-detection and hallucination-detection paper reports these
three numbers, and interviewers for evaluation/safety roles ask you to write them without
sklearn. The traps are ties (a single sort order is not a threshold) and conventions (which
class is positive, which AUPR, which FPR). Getting them right out loud signals expertise.

Problem
-------
NumPy only. `scores` (n,) float, higher = more likely positive; `labels` (n,) with 1 = positive,
0 = negative. Both classes must be present, otherwise raise ValueError.

Thresholds are the unique score values. At threshold t, predict positive iff score >= t, so all
samples tied at t switch together.

  * roc_curve(scores, labels) -> (fpr, tpr, thresholds)
        thresholds: np.inf followed by the unique scores in decreasing order (length u + 1).
        fpr[j], tpr[j]: false/true positive rate when predicting positive iff score >= thresholds[j].
        So the curve starts at (0, 0) and ends at (1, 1).
  * auroc(scores, labels) -> float
        Area under that curve by the trapezoid rule. (It then equals the probability that a random
        positive scores higher than a random negative, with ties counted 1/2.)
  * average_precision(scores, labels) -> float
        AUPR as average precision, the step-wise sum over the thresholds:
            AP = sum_j (R_j - R_{j-1}) * P_j,   R = recall = tpr, P_j = TP_j / (TP_j + FP_j),
        with R_0 = 0 at the (0, 0) point. No interpolation (this is sklearn's definition).
  * fpr_at_tpr(scores, labels, tpr_level=0.95) -> float
        The smallest FPR over the thresholds whose TPR >= tpr_level, i.e. the FPR at the highest
        threshold that reaches the TPR level.

Examples
--------
    scores = [0.9, 0.8, 0.7, 0.6, 0.55, 0.4];  labels = [1, 1, 0, 1, 0, 0]
    auroc(scores, labels)              -> 0.8889   (8 of the 9 positive/negative pairs are ordered right)
    average_precision(scores, labels)  -> 0.9167   ((1 + 1 + 3/4) / 3)
    fpr_at_tpr(scores, labels)         -> 0.3333   (all 3 positives needed: threshold 0.6 lets in 0.7)
    auroc([0.5, 0.5], [1, 0])          -> 0.5      (a tie is a coin flip, not 0 or 1)

Aim for
-------
O(n log n): one sort, cumulative sums, then keep the last index of every run of equal scores.
"""

from __future__ import annotations

import numpy as np


def roc_curve(scores: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def auroc(scores: np.ndarray, labels: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def average_precision(scores: np.ndarray, labels: np.ndarray) -> float:
    # TODO: your code here
    raise NotImplementedError


def fpr_at_tpr(scores: np.ndarray, labels: np.ndarray, tpr_level: float = 0.95) -> float:
    # TODO: your code here
    raise NotImplementedError
