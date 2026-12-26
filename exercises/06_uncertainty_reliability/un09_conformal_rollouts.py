"""un09 · Conformal Intervals for Multi-Step Rollouts  (medium · 30 min)

Skills: column-wise order statistics, union bound (NumPy)     Similar: Stankeviciute et al. 2021 (CF-RNN)
Why it matters: a world model that imagines H steps ahead is only useful for safe planning if
the imagined states come with error bars you can trust. Split conformal per horizon is the
simplest calibrated answer, and the per-step vs joint coverage distinction is exactly the kind
of subtlety a model-safety interviewer probes: "95% per step" is not "95% for the trajectory".

Problem
-------
NumPy. A model predicts H future latent states for each trajectory. For n calibration
trajectories you have predictions and ground truth of shape (n, H, D).

  * rollout_errors(pred, true) -> (n, H)
        e[i, h] = || pred[i, h] - true[i, h] ||_2 (Euclidean norm over the last axis).
  * conformal_radii(cal_errors, alpha) -> (H,)
        Split conformal, independently for every horizon h: with k = ceil((n + 1) * (1 - alpha)),
        r_h = the k-th smallest of cal_errors[:, h]; np.inf for every h if k > n.
        Then P(e_h <= r_h) >= 1 - alpha for each h separately (per-step coverage).
  * bonferroni_radii(cal_errors, alpha) -> (H,)
        conformal_radii at level alpha / H. By the union bound,
        P(e_h <= r_h for all h) >= 1 - alpha (joint coverage of the whole trajectory).
  * coverage(errors, radii) -> (per_step (H,), joint float)
        per_step[h] = fraction of trajectories with errors[:, h] <= radii[h];
        joint = fraction of trajectories with errors[:, h] <= radii[h] for every h.

Exchangeability is required ACROSS trajectories (whole trajectories are the data points), not
across time steps within a trajectory: the H errors of one trajectory may be arbitrarily
dependent, which is why each horizon gets its own quantile.

Examples
--------
    cal_errors = np.arange(1., 11.)[:, None] * [1., 2.]     # (10, 2): column h is (h+1) * [1..10]
    conformal_radii(cal_errors, 0.2)   -> [9., 18.]           (k = ceil(11 * 0.8) = 9)
    bonferroni_radii(cal_errors, 0.2)  -> [10., 20.]          (alpha/H = 0.1: k = ceil(11 * 0.9) = 10)
    bonferroni_radii(cal_errors, 0.1)  -> [inf, inf]          (k = ceil(11 * 0.95) = 11 > 10)

Aim for
-------
No Python loops: sort (or partition) along axis 0 once.
"""

from __future__ import annotations

import math

import numpy as np


def rollout_errors(pred: np.ndarray, true: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def conformal_radii(cal_errors: np.ndarray, alpha: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def bonferroni_radii(cal_errors: np.ndarray, alpha: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def coverage(errors: np.ndarray, radii: np.ndarray) -> tuple[np.ndarray, float]:
    # TODO: your code here
    raise NotImplementedError
