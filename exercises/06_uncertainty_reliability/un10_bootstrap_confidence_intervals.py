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


def bootstrap_ci(
    x: np.ndarray, alpha: float = 0.05, n_boot: int = 2000, rng: np.random.Generator | None = None
) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def paired_bootstrap_diff_ci(
    a: np.ndarray, b: np.ndarray, alpha: float = 0.05, n_boot: int = 2000, rng: np.random.Generator | None = None
) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def wilson_interval(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def episodes_needed(p: float, half_width: float, alpha: float = 0.05) -> int:
    # TODO: your code here
    raise NotImplementedError
