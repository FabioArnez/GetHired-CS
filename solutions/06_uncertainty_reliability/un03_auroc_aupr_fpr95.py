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

# >>> HIDE
HINTS = [
    "Sort by score, descending. Walking down the sorted list, cumsum(labels) is the number of true "
    "positives above each cut and cumsum(1 - labels) the number of false positives.",
    "Ties: a threshold admits a whole group of equal scores at once, so only the LAST position of every "
    "run of equal sorted scores is a valid ROC point (mask = np.r_[s[1:] != s[:-1], True]).",
    "Prepend the (0, 0) point with threshold np.inf. AUROC = sum(diff(fpr) * (tpr[1:] + tpr[:-1]) / 2).",
    "AP: precision at each kept point is TP / (TP + FP), recall is TP / P; AP = sum(diff(recall) * precision). "
    "FPR@95: the first index (from the top) with tpr >= level; np.argmax on a boolean array finds it.",
]
# <<< HIDE


def roc_curve(scores: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels).astype(bool)
    n_pos = int(labels.sum())
    n_neg = labels.size - n_pos
    if n_pos == 0 or n_neg == 0:
        raise ValueError("need at least one positive and one negative")
    order = np.argsort(-scores, kind="stable")
    s, y = scores[order], labels[order]
    tp = np.cumsum(y)
    fp = np.cumsum(~y)
    # A threshold t admits every sample with score >= t, i.e. whole tie groups:
    # keep only the last index of each run of equal scores.
    last = np.r_[s[1:] != s[:-1], True]
    tpr = np.r_[0.0, tp[last] / n_pos]
    fpr = np.r_[0.0, fp[last] / n_neg]
    thresholds = np.r_[np.inf, s[last]]
    return fpr, tpr, thresholds
    # <<< SOLUTION


def auroc(scores: np.ndarray, labels: np.ndarray) -> float:
    # >>> SOLUTION
    fpr, tpr, _ = roc_curve(scores, labels)
    # Trapezoid: a tie group moves diagonally, which is exactly the "ties count 1/2" convention.
    return float(np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2.0))
    # <<< SOLUTION


def average_precision(scores: np.ndarray, labels: np.ndarray) -> float:
    # >>> SOLUTION
    fpr, tpr, _ = roc_curve(scores, labels)
    labels = np.asarray(labels).astype(bool)
    n_pos, n_neg = labels.sum(), labels.size - labels.sum()
    tp, fp = tpr[1:] * n_pos, fpr[1:] * n_neg  # counts at every real threshold (skip the (0, 0) point)
    precision = tp / (tp + fp)  # never 0/0: every threshold admits at least one sample
    return float(np.sum(np.diff(tpr) * precision))
    # <<< SOLUTION


def fpr_at_tpr(scores: np.ndarray, labels: np.ndarray, tpr_level: float = 0.95) -> float:
    # >>> SOLUTION
    fpr, tpr, _ = roc_curve(scores, labels)
    # fpr and tpr are non-decreasing as the threshold drops, so the first point reaching the TPR level
    # has the smallest FPR among all points that reach it. It exists because tpr[-1] = 1.
    return float(fpr[np.argmax(tpr >= tpr_level)])
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(n log n) for the sort, O(n) afterwards. The brute-force Mann-Whitney AUROC is
#   O(n_pos * n_neg); a rank-based O(n log n) alternative is
#   AUROC = (sum of positive ranks - n_pos (n_pos + 1) / 2) / (n_pos n_neg) with average ranks for ties.
# * Ties are the classic bug: sorting and stepping one sample at a time makes the curve depend on
#   the arbitrary order within a tie group (a constant score can give AUROC 0 or 1 instead of 0.5).
#   Quantised or verbalised confidences (LLMs saying "80%") have huge tie groups.
# * AUPR definitions differ: average precision (step-wise, used here and by sklearn) vs trapezoidal
#   area under the PR curve (optimistic: linear interpolation in PR space is not achievable, Davis &
#   Goadrich 2006). Say which one you report.
# * Baselines: a random scorer has AUROC 0.5 but AP ~ prevalence of the positive class. That is why
#   AUPR is informative under heavy imbalance: AUROC can look great while precision at useful recall
#   is poor, because FPR divides by the (huge) number of negatives.
# * OoD conventions (read every paper's footnote):
#     - AUROC is symmetric: swapping which set is positive and negating the scores gives the same
#       value, so "ID positive" and "OoD positive" agree.
#     - AUPR is not: AUPR-In treats in-distribution as positive (score = confidence), AUPR-Out treats
#       OoD as positive (score = -confidence). They differ a lot when the sets have different sizes.
#     - FPR@95%TPR (Liang et al. 2018, ODIN convention): ID is positive; it is the fraction of OoD
#       samples accepted when 95% of ID samples are accepted. Some papers instead take OoD as
#       positive (FPR of ID at 95% OoD recall): different number, same name.
#     - Some implementations interpolate the ROC to hit TPR = 0.95 exactly; this one takes the first
#       real threshold reaching it (conservative).
# * Follow-ups:
#     - "Why AUROC for OoD/failure detection?" Threshold-free and prevalence-free. Its limit: it
#       averages over all thresholds, including useless ones; report an operating point too
#       (FPR@95, or the risk at a target coverage in selective prediction, un11).
#     - "Confidence intervals?" Bootstrap over samples (un10), or DeLong's variance for AUROC.
#     - "AUROC of what?" Failure detection: positives = correct predictions, scored by confidence;
#       OoD: positives = ID samples; hallucination detection: positives = hallucinated answers,
#       scored by an uncertainty (entropy, semantic entropy). Always state it.
# * Related: un07 (OoD scores to feed into this), un10 (bootstrap), un11 (AURC).
# <<< HIDE
