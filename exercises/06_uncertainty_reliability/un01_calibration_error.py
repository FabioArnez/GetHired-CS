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


def top_label(probs: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Given helper: top-label confidence and correctness of a classifier's (n, C) probabilities."""
    probs = np.asarray(probs, dtype=float)
    return probs.max(axis=1), probs.argmax(axis=1) == np.asarray(labels)


def reliability_bins(
    conf: np.ndarray, correct: np.ndarray, n_bins: int = 15
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def ece_mce(conf: np.ndarray, correct: np.ndarray, n_bins: int = 15) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError
