"""np21 · Monte Carlo and Importance Sampling  (medium · 25 min)

Skills: standard errors, confidence intervals, likelihood-ratio weights, ESS    Similar: Owen, Monte Carlo book (IS chapter)
Why it matters: every expectation you cannot integrate (an ELBO, a policy gradient, a failure
probability of a controller) is estimated by Monte Carlo, and a researcher is expected to report
it with an error bar. Importance sampling is the tool for rare events (safety-critical robotics,
tail risks) and for off-policy RL; self-normalised IS is what you use when the target density is
only known up to a constant (Bayesian posteriors, energy-based models).

Problem
-------
  * mc_estimate(f, sample, n, rng) -> (mean, stderr, (lo, hi))
        Plain Monte Carlo for E[f(X)]: x = sample(n, rng) draws n samples, f is vectorised.
        stderr = sample standard deviation of f(x) (ddof=1) / sqrt(n); the 95% interval is
        mean -/+ 1.96 * stderr.
  * tail_prob_plain(a, n, rng) -> (estimate, stderr)
        P(X > a) for X ~ N(0, 1) by plain Monte Carlo (the mean of the indicator 1[x > a]).
  * tail_prob_is(a, n, rng, shift=None) -> (estimate, stderr)
        The same probability by importance sampling with the proposal q = N(shift, 1)
        (shift defaults to a): draw x ~ q, weight w(x) = p(x) / q(x) with p = N(0, 1), and
        average 1[x > a] * w(x). stderr as in mc_estimate, applied to 1[x > a] * w(x).
        Simplify log w(x) by hand before coding it.
  * self_normalised_is(f, log_target, sample_proposal, log_proposal, n, rng) -> (estimate, ess)
        E_p[f(X)] when p is known only up to a constant: log_target(x) = log p(x) + c with an
        unknown (possibly huge, e.g. +1000) c. With x = sample_proposal(n, rng) and
        log w = log_target(x) - log_proposal(x), normalise the weights to sum to 1 (stably) and
        return sum_i w_i f(x_i) and the effective sample size ess = 1 / sum_i w_i^2.

Examples
--------
    rng = np.random.default_rng(0)
    mc_estimate(lambda x: x ** 2, lambda n, r: r.standard_normal(n), 100_000, rng)
        -> (about 1.0, about 0.0045, (about 0.991, about 1.009))
    tail_prob_is(4.0, 10_000, rng)     -> (about 3.17e-5, about 7e-7)
    tail_prob_plain(4.0, 10_000, rng)  -> usually (0.0, 0.0): no sample ever lands beyond 4

Aim for
-------
Vectorised, O(n). Work with log-weights and subtract their max before exponentiating.
"""

from __future__ import annotations

from typing import Callable

import numpy as np


Z95 = 1.959963984540054  # 97.5% quantile of N(0, 1)


def mc_estimate(
    f: Callable[[np.ndarray], np.ndarray],
    sample: Callable[[int, np.random.Generator], np.ndarray],
    n: int,
    rng: np.random.Generator,
) -> tuple[float, float, tuple[float, float]]:
    # TODO: your code here
    raise NotImplementedError


def tail_prob_plain(a: float, n: int, rng: np.random.Generator) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def tail_prob_is(a: float, n: int, rng: np.random.Generator, shift: float | None = None) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def self_normalised_is(
    f: Callable[[np.ndarray], np.ndarray],
    log_target: Callable[[np.ndarray], np.ndarray],
    sample_proposal: Callable[[int, np.random.Generator], np.ndarray],
    log_proposal: Callable[[np.ndarray], np.ndarray],
    n: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError
