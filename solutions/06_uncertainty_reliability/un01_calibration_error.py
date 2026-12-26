"""un01 · Expected Calibration Error and Reliability Bins  (easy · 20 min)

Skills: binning with searchsorted/bincount, masked averages (NumPy)     Similar: Guo et al. 2017 (ECE)
Why it matters: ECE is the first calibration number anyone reports, and the first one an
expert interviewer pokes at: which confidence, which bin edges, what happens to empty bins,
why the estimate is biased. Writing it cleanly in ten minutes, and stating the conventions
out loud, is table stakes for model-evaluation and AI-safety roles.

Problem
-------
NumPy only.

For n predictions you get a confidence `conf[i]` in [0, 1] and whether the prediction was
right, `correct[i]` (bool). For a classifier these are the top-label quantities, which the
given helper `top_label(probs, labels)` computes: conf = max_c p_c, correct = (argmax == label).

Split [0, 1] into `n_bins` equal-width bins with edges e_b = b / n_bins. Bin b (0-indexed)
holds the confidences in the half-open interval (e_b, e_{b+1}]; the single value conf = 0 goes
into the first bin. With n_bins = 4: 0 and 0.25 -> bin 0, 0.5 -> bin 1, 1.0 -> bin 3.

Implement

  * reliability_bins(conf, correct, n_bins=15) -> (acc, avg_conf, count)
        Three arrays of shape (n_bins,): the accuracy (fraction correct) of each bin, its mean
        confidence, and its number of samples (integer array). Empty bins have count 0 and
        acc = avg_conf = nan.
  * ece_mce(conf, correct, n_bins=15) -> (ece, mce), two Python floats:
        ece = sum_b (count_b / n) * |acc_b - avg_conf_b|
        mce = max_b |acc_b - avg_conf_b|
        Both run over the non-empty bins only (an empty bin must not turn the result into nan).

You may assume n >= 1.

Examples
--------
    conf    = [0.9, 0.9, 0.6, 0.3]
    correct = [True, False, True, False]
    reliability_bins(conf, correct, n_bins=2)
        -> acc [0.0, 0.6667], avg_conf [0.3, 0.8], count [1, 3]
    ece_mce(conf, correct, n_bins=2)
        -> (0.175, 0.3)          # 1/4 * 0.3 + 3/4 * |0.6667 - 0.8| = 0.075 + 0.1

Shapes
------
    conf (n,) float, correct (n,) bool  ->  acc, avg_conf (n_bins,) float, count (n_bins,) int

Aim for
-------
No Python loop over samples (a loop over bins is acceptable; np.bincount avoids even that).
Say the bin convention and the top-label choice out loud before you code.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "First compute, for every sample, the index of its bin (an integer in [0, n_bins - 1]). "
    "Everything else is a per-bin sum.",
    "edges = np.linspace(0, 1, n_bins + 1); np.searchsorted(edges, conf, side='left') returns i with "
    "edges[i-1] < conf <= edges[i], so the bin is i - 1. Clip to [0, n_bins - 1] so that conf = 0 lands in bin 0.",
    "np.bincount(idx, weights=w, minlength=n_bins) gives per-bin sums of w. Divide by the counts where "
    "count > 0 and write nan elsewhere.",
    "ece_mce: keep only bins with count > 0, gap = |acc - avg_conf|, ece = sum(count / n * gap), mce = gap.max().",
]
# <<< HIDE


def top_label(probs: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Given helper: top-label confidence and correctness of a classifier's (n, C) probabilities."""
    probs = np.asarray(probs, dtype=float)
    return probs.max(axis=1), probs.argmax(axis=1) == np.asarray(labels)


def reliability_bins(
    conf: np.ndarray, correct: np.ndarray, n_bins: int = 15
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # >>> SOLUTION
    conf = np.asarray(conf, dtype=float)
    correct = np.asarray(correct, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    # side="left": edges[i-1] < c <= edges[i]  ->  bin i - 1, i.e. right-closed bins (lo, hi].
    # c = 0 gives i = 0 -> -1, clipped into the first bin (the stated convention).
    idx = np.clip(np.searchsorted(edges, conf, side="left") - 1, 0, n_bins - 1)
    count = np.bincount(idx, minlength=n_bins)
    sum_correct = np.bincount(idx, weights=correct, minlength=n_bins)
    sum_conf = np.bincount(idx, weights=conf, minlength=n_bins)
    nonempty = count > 0
    safe = np.maximum(count, 1)  # avoid 0/0 warnings; empty bins are overwritten with nan
    acc = np.where(nonempty, sum_correct / safe, np.nan)
    avg_conf = np.where(nonempty, sum_conf / safe, np.nan)
    return acc, avg_conf, count
    # <<< SOLUTION


def ece_mce(conf: np.ndarray, correct: np.ndarray, n_bins: int = 15) -> tuple[float, float]:
    # >>> SOLUTION
    acc, avg_conf, count = reliability_bins(conf, correct, n_bins)
    keep = count > 0  # empty bins carry no mass and an undefined gap: skip them
    gap = np.abs(acc[keep] - avg_conf[keep])
    weights = count[keep] / count.sum()
    return float(np.sum(weights * gap)), float(gap.max())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(n + n_bins) time and O(n_bins) memory with bincount (O(n log n_bins) with
#   searchsorted). A loop over bins with boolean masks is O(n * n_bins): fine, but say it.
# * Conventions to state out loud:
#     - top-label calibration: P(correct | conf = c) = c for the max probability only. Stronger
#       notions: classwise ECE (every class probability, one-vs-rest) and canonical/full
#       calibration (the whole vector), which are much harder to estimate.
#     - bins (lo, hi] with 0 in the first bin; np.digitize(conf, edges, right=True) - 1 is an
#       equivalent one-liner. Using floor(conf * M) instead silently changes the edge
#       convention and needs a special case for conf = 1.0.
#     - L1 gap weighted by bin mass. "ECE_2" uses squared gaps (with a square root), MCE the max.
# * Pitfalls an expert interviewer expects you to know:
#     - Two biases pull in opposite directions. Finite samples bias ECE upwards: within-bin
#       sampling noise makes |acc_b - conf_b| > 0 even for a perfect model (see the small-sample
#       test); the bias grows with n_bins and shrinks with n. Binning biases it downwards: the
#       binned quantity lower-bounds the true calibration error, because over- and
#       under-confidence inside one bin cancel (Kumar et al. 2019).
#     - Equal-width bins leave most bins almost empty for a modern network (confidences pile up
#       near 1). Equal-mass (adaptive) bins, e.g. quantiles of conf, are the usual fix
#       (Nixon et al. 2019), and debiased estimators exist (Kumar et al. 2019).
#     - ECE is not a proper scoring rule: a model that always predicts its average accuracy has
#       ECE = 0 and is useless. Always report it next to accuracy and a proper score (NLL, Brier).
#     - MCE is dominated by tiny bins; report the bin counts next to it.
# * Follow-ups:
#     - "How would you fix a high ECE?" Post-hoc: temperature scaling (un02), vector/matrix
#       scaling, histogram binning, isotonic regression. Training-time: label smoothing, focal loss,
#       mixup (these can also hurt calibration after temperature scaling).
#     - "Is my LLM calibrated?" Same code, with conf = the model's stated or token-level probability
#       that its answer is correct and correct = graded answer; this is the setting of hallucination
#       detection, where confidence 0 is possible (hence the conf = 0 convention).
#     - "Reliability diagram?" Plot avg_conf (x) against acc (y) per non-empty bin, with the
#       diagonal and the bin counts as a histogram underneath.
# * Related: un02 (temperature scaling), un11 (selective prediction), un12/un13 (calibration after
#   quantisation).
# <<< HIDE
