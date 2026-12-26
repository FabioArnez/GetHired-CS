"""un10 · Bootstrap Confidence Intervals and Seed Budgets  (medium · 25 min)

Skills: vectorized resampling, pairing, binomial intervals (NumPy)     Similar: rliable (Agarwal et al. 2021)
Why it matters: "method A succeeds on 87% of episodes, B on 83%: is A better?" is the daily
question of a model-evaluation team, and the core of experimental-design interviews. You are
expected to produce an interval, pair the comparison when both methods ran on the same
episodes, know when the normal approximation fails, and size an evaluation before running it.

Problem
-------
NumPy (+ statistics.NormalDist for normal quantiles; no scipy). Outcomes are arrays of 0/1 (or
any real per-episode scores). `rng` is a np.random.Generator; use it for all randomness.
Two-sided intervals at level 1 - alpha; z = NormalDist().inv_cdf(1 - alpha / 2).

  * bootstrap_ci(x, alpha=0.05, n_boot=2000, rng=None) -> (lo, hi)
        Percentile bootstrap CI of the mean of x: draw n_boot resamples of size n with replacement,
        compute their means, return the alpha/2 and 1 - alpha/2 quantiles (np.quantile default).
        rng=None means np.random.default_rng(0).
  * paired_bootstrap_diff_ci(a, b, alpha=0.05, n_boot=2000, rng=None) -> (lo, hi)
        a[i], b[i] are the outcomes of methods A and B on the SAME episode i. CI of mean(a) - mean(b):
        resample episode indices, and use the same indices for a and b.
  * wilson_interval(k, n, alpha=0.05) -> (lo, hi)
        Wilson score interval for a success probability after k successes in n trials:
            center = (p + z^2 / (2n)) / (1 + z^2 / n),   p = k / n
            half   = z / (1 + z^2 / n) * sqrt(p (1 - p) / n + z^2 / (4 n^2))
        It is the set of p0 that a two-sided score test does not reject: |p - p0| <= z sqrt(p0 (1 - p0) / n).
  * episodes_needed(p, half_width, alpha=0.05) -> int
        Smallest n with z * sqrt(p (1 - p) / n) <= half_width (normal approximation), at least 1.

All functions return Python floats (and an int for episodes_needed).

Examples
--------
    wilson_interval(0, 10)              -> (0.0, 0.2775)     (Wald would give the useless (0, 0))
    episodes_needed(0.5, 0.05)          -> 385               (the classic "+-5% at 95%" number)
    bootstrap_ci(np.ones(50))           -> (1.0, 1.0)
    paired_bootstrap_diff_ci(x, x)      -> (0.0, 0.0)

Aim for
-------
No Python loop over bootstrap replicates: draw an (n_boot, n) index matrix in one call.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

# >>> HIDE
HINTS = [
    "idx = rng.integers(0, n, size=(n_boot, n)) gives all resamples at once; x[idx].mean(axis=1) is the "
    "vector of bootstrap means.",
    "Percentile CI: np.quantile(boot_means, [alpha / 2, 1 - alpha / 2]). Paired: (a[idx] - b[idx]).mean(1) "
    "with ONE idx matrix for both arrays.",
    "Wilson: z = NormalDist().inv_cdf(1 - alpha / 2); translate the two formulas literally; clip to [0, 1] "
    "against round-off.",
    "episodes_needed: solve z * sqrt(p (1 - p) / n) <= h for n: n >= z^2 p (1 - p) / h^2, then math.ceil and max(1, .).",
]
# <<< HIDE


def bootstrap_ci(
    x: np.ndarray, alpha: float = 0.05, n_boot: int = 2000, rng: np.random.Generator | None = None
) -> tuple[float, float]:
    # >>> SOLUTION
    rng = np.random.default_rng(0) if rng is None else rng
    x = np.asarray(x, dtype=float)
    idx = rng.integers(0, x.size, size=(n_boot, x.size))  # every resample at once
    boot_means = x[idx].mean(axis=1)
    lo, hi = np.quantile(boot_means, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)
    # <<< SOLUTION


def paired_bootstrap_diff_ci(
    a: np.ndarray, b: np.ndarray, alpha: float = 0.05, n_boot: int = 2000, rng: np.random.Generator | None = None
) -> tuple[float, float]:
    # >>> SOLUTION
    rng = np.random.default_rng(0) if rng is None else rng
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)  # per-episode difference
    idx = rng.integers(0, d.size, size=(n_boot, d.size))  # resample EPISODES, same for both methods
    lo, hi = np.quantile(d[idx].mean(axis=1), [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)
    # <<< SOLUTION


def wilson_interval(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    # >>> SOLUTION
    z = NormalDist().inv_cdf(1 - alpha / 2)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z / denom * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return max(0.0, center - half), min(1.0, center + half)
    # <<< SOLUTION


def episodes_needed(p: float, half_width: float, alpha: float = 0.05) -> int:
    # >>> SOLUTION
    z = NormalDist().inv_cdf(1 - alpha / 2)
    return max(1, math.ceil(z**2 * p * (1 - p) / half_width**2))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: bootstrap O(n_boot * n) time and memory for the index matrix (chunk it if n is huge).
#   n_boot = 2000-10000 for 95% percentile intervals; the Monte Carlo error of the endpoints shrinks like
#   1 / sqrt(n_boot).
# * Pairing: Var(mean(a) - mean(b)) = (Var a + Var b - 2 Cov(a, b)) / n. When both methods face the
#   same episodes (same seeds, same start states), outcomes are positively correlated (hard episodes
#   are hard for both) and pairing removes that shared variance. Resampling a and b independently
#   throws the pairing away and can turn a clear win into "not significant". The paired analogue of a
#   t-test; McNemar's test is the exact paired test for 0/1 outcomes.
# * Percentile bootstrap caveats: it under-covers for small n and for statistics near a boundary
#   (success rate near 0 or 1: all resamples of an all-success run give 1.0, a zero-width interval).
#   Use Wilson (or Clopper-Pearson, exact but conservative) for a single proportion; BCa or studentized
#   bootstrap for skewed statistics.
# * Wald (p +- z sqrt(p (1 - p) / n)) is the interval NOT to use: zero width at p = 0 or 1, and poor
#   coverage for small n or extreme p (Brown, Cai & DasGupta 2001). Wilson fixes both by inverting the
#   score test (variance evaluated at the hypothesized p0, not at the estimate).
# * Budgets: half-width ~ z sqrt(p (1 - p) / n) is largest at p = 0.5; +-5% needs 385 episodes, +-2%
#   needs 2401, +-1% needs 9604: halving the width costs 4x the episodes. To detect a DIFFERENCE, size
#   for the paired difference's variance, plus power (a z_{1 - beta} term), not for each method's width.
# * Seeds vs episodes (RL, world models, robotics): episodes within one training seed are not
#   independent of the seed's quality. Variance has two levels (between training seeds, between
#   episodes); the bootstrap must resample at the top level (seeds), possibly stratified by task, as in
#   rliable (Agarwal et al. 2021; also IQM as a robust aggregate). With 3 seeds no interval is
#   trustworthy: Henderson et al. 2018 and Colas et al. 2018 discuss how many seeds are needed.
# * Follow-ups:
#     - "Many comparisons?" Control the family-wise error (Holm-Bonferroni) or the FDR
#       (Benjamini-Hochberg); pre-register the primary comparison.
#     - "Early stopping when it looks significant?" Optional stopping inflates false positives; use
#       sequential tests (e.g. anytime-valid confidence sequences) instead.
#     - "CI for AUROC or ECE?" The same bootstrap over samples (un01, un03): recompute the metric on
#       every resample.
# * Related: un03 (metrics to bootstrap), un08/un09 (conformal: guarantees without resampling).
# <<< HIDE
