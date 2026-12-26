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

# >>> HIDE
HINTS = [
    "rollout_errors is one call: np.linalg.norm(pred - true, axis=-1).",
    "conformal_radii: k = math.ceil((n + 1) * (1 - alpha)); if k > n return np.full(H, np.inf); "
    "otherwise np.sort(cal_errors, axis=0)[k - 1] is the k-th smallest of every column at once.",
    "bonferroni_radii(cal_errors, alpha) = conformal_radii(cal_errors, alpha / H) with H = cal_errors.shape[1].",
    "coverage: covered = errors <= radii (broadcasts (m, H) against (H,)); per_step = covered.mean(0), "
    "joint = covered.all(1).mean().",
]
# <<< HIDE


def rollout_errors(pred: np.ndarray, true: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return np.linalg.norm(np.asarray(pred, dtype=float) - np.asarray(true, dtype=float), axis=-1)
    # <<< SOLUTION


def conformal_radii(cal_errors: np.ndarray, alpha: float) -> np.ndarray:
    # >>> SOLUTION
    cal_errors = np.asarray(cal_errors, dtype=float)
    n, H = cal_errors.shape
    k = math.ceil((n + 1) * (1 - alpha))
    if k > n:  # not enough calibration trajectories for this level: trivial (infinite) radii
        return np.full(H, np.inf)
    return np.partition(cal_errors, k - 1, axis=0)[k - 1]  # k-th smallest of every horizon
    # <<< SOLUTION


def bonferroni_radii(cal_errors: np.ndarray, alpha: float) -> np.ndarray:
    # >>> SOLUTION
    H = np.asarray(cal_errors).shape[1]
    return conformal_radii(cal_errors, alpha / H)  # union bound over the H horizons
    # <<< SOLUTION


def coverage(errors: np.ndarray, radii: np.ndarray) -> tuple[np.ndarray, float]:
    # >>> SOLUTION
    covered = np.asarray(errors) <= np.asarray(radii)[None, :]  # (m, H)
    return covered.mean(axis=0), float(covered.all(axis=1).mean())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: O(n H) with np.partition (O(n H log n) with a sort); coverage O(m H).
# * Per-step vs joint: per-step radii give P(e_h <= r_h) >= 1 - alpha for each h, but the whole
#   trajectory stays inside its tube with a probability anywhere between 1 - H alpha (worst case) and
#   1 - alpha (perfectly dependent errors); about (1 - alpha)^H if the horizons were independent.
#   Bonferroni restores joint validity for any dependence,
#   at the price of wider radii, and of calibration size: it needs n >= H / alpha - 1 trajectories
#   (H = 10, alpha = 0.05 -> 199), otherwise every radius is infinite.
# * A sharper joint alternative: one scalar score per trajectory, s_i = max_h e_ih / sigma_h, with scales
#   sigma_h fixed beforehand (from a separate split or a model's predicted std); calibrate a single
#   quantile q and use radii q * sigma_h. Exact joint coverage 1 - alpha with no union bound, and it
#   exploits the correlation between horizons. (Estimating sigma_h on the calibration set itself breaks
#   the exchangeability argument: use a separate split.) Copula-based approaches are a middle ground.
# * Exchangeability, precisely: the calibration and test TRAJECTORIES must be exchangeable (e.g.
#   independent episodes from the same start-state distribution and policy). Time steps within a
#   trajectory are not exchangeable and do not need to be. It breaks when the planner's policy changes
#   the state distribution (you calibrated on a data-collection policy but act with the planner), under
#   sim-to-real shift, or if you calibrate on overlapping windows of one long trajectory.
# * Why this matters for world models (calibrated imagination): model-based planning (MPC/MPPI over a
#   JEPA-style latent world model) optimises through imagined rollouts; compounding error makes step h
#   increasingly unreliable. Horizon-wise conformal radii turn "the model might be wrong" into a
#   calibrated tube around every imagined state: use it to truncate the planning horizon where the radius
#   exceeds a task tolerance, to constrain plans so that the tube avoids unsafe regions (a
#   chance-constraint with a distribution-free guarantee), or as a trigger to fall back to a safe policy.
#   In latent space the norm must be meaningful (a whitened or SIGReg-isotropic latent helps; in an
#   anisotropic latent a Euclidean ball over-covers the dominant directions).
# * Follow-ups:
#     - "Shift between calibration and deployment?" Weighted conformal with density-ratio weights, or
#       online adaptive conformal (ACI) that updates alpha_t from the observed miscoverage.
#     - "Per-dimension intervals instead of a ball?" Use a max-over-dimensions normalised score, or a
#       Bonferroni over H * D coordinates (wide), or ellipsoids with a learned covariance.
#     - "How many calibration trajectories?" Conditional on one calibration draw, coverage is
#       Beta(k, n + 1 - k) distributed (continuous scores): at alpha = 0.1 its sd is about 1% for
#       n = 1000 and about 3% for n = 100.
# * Related: un08 (split conformal basics), un06 (ensembles as the scale sigma_h), un10 (evaluation stats).
# <<< HIDE
