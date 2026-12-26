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

# >>> HIDE
HINTS = [
    "mc_estimate: v = f(sample(n, rng)); mean = v.mean(); stderr = v.std(ddof=1) / sqrt(n).",
    "For p = N(0, 1) and q = N(s, 1): log p(x) - log q(x) = -x^2/2 + (x - s)^2/2 = -s x + s^2/2. "
    "Draw x = s + rng.standard_normal(n) and average (x > a) * exp(-s x + s^2 / 2).",
    "Self-normalised IS: log_w = log_target(x) - log_proposal(x); w = exp(log_w - log_w.max()); "
    "w /= w.sum(). The unknown constant cancels in the normalisation. ess = 1 / (w ** 2).sum().",
]
# <<< HIDE

Z95 = 1.959963984540054  # 97.5% quantile of N(0, 1)


def mc_estimate(
    f: Callable[[np.ndarray], np.ndarray],
    sample: Callable[[int, np.random.Generator], np.ndarray],
    n: int,
    rng: np.random.Generator,
) -> tuple[float, float, tuple[float, float]]:
    # >>> SOLUTION
    values = np.asarray(f(sample(n, rng)), dtype=np.float64)
    mean = float(values.mean())
    stderr = float(values.std(ddof=1) / np.sqrt(n))  # CLT: the error of the mean shrinks as 1/sqrt(n)
    return mean, stderr, (mean - Z95 * stderr, mean + Z95 * stderr)
    # <<< SOLUTION


def tail_prob_plain(a: float, n: int, rng: np.random.Generator) -> tuple[float, float]:
    # >>> SOLUTION
    hits = (rng.standard_normal(n) > a).astype(np.float64)
    return float(hits.mean()), float(hits.std(ddof=1) / np.sqrt(n))
    # <<< SOLUTION


def tail_prob_is(a: float, n: int, rng: np.random.Generator, shift: float | None = None) -> tuple[float, float]:
    # >>> SOLUTION
    s = a if shift is None else shift
    x = s + rng.standard_normal(n)  # x ~ q = N(s, 1): about half the samples land beyond a when s = a
    log_w = -s * x + 0.5 * s * s  # log N(x; 0, 1) - log N(x; s, 1)
    values = (x > a) * np.exp(log_w)
    return float(values.mean()), float(values.std(ddof=1) / np.sqrt(n))
    # <<< SOLUTION


def self_normalised_is(
    f: Callable[[np.ndarray], np.ndarray],
    log_target: Callable[[np.ndarray], np.ndarray],
    sample_proposal: Callable[[int, np.random.Generator], np.ndarray],
    log_proposal: Callable[[np.ndarray], np.ndarray],
    n: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    # >>> SOLUTION
    x = sample_proposal(n, rng)
    log_w = log_target(x) - log_proposal(x)
    w = np.exp(log_w - np.max(log_w))  # the unknown constant (and overflow) disappears here
    w /= w.sum()
    estimate = float(np.sum(w * f(x)))
    ess = float(1.0 / np.sum(w**2))  # between 1 (one weight dominates) and n (uniform weights)
    return estimate, ess
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(n) for all estimators. The error falls as 1/sqrt(n) whatever the dimension: 100x more
#   samples for one more digit. Variance reduction (IS, control variates, antithetic sampling,
#   quasi-Monte Carlo) changes the constant, not the rate (QMC can do better for smooth f).
# * Why plain MC fails for rare events: the relative error of p_hat is sqrt((1 - p) / (n p)).
#   For p = 3.2e-5 you need ~3e6 samples for 10% relative error, and with n = 1e4 you usually see
#   zero hits -- and the sample standard error is then also 0, a confidently wrong "0 +- 0".
# * Why the shifted proposal works: it puts about half the samples in the region that matters
#   (x > a); the weights exp(-a x + a^2/2) are all < exp(-a^2/2) there, so the estimator has tiny
#   variance. Shifting to the dominating point (the most likely point of the rare set) is the
#   "exponential tilting" / large-deviations rule.
# * IS can also make things worse: if q has lighter tails than p * |f|, the weights have infinite
#   variance, and the reported stderr can look fine while the estimate is wrong. Watch the ESS and
#   the largest normalised weight.
# * Self-normalised IS is biased (a ratio of two estimates) but consistent; the bias is O(1/n).
#   It is what particle filters and posterior reweighting use. ESS = 1 / sum w_i^2 is Kish's
#   effective sample size.
# * The 95% interval relies on the CLT; for heavy-tailed or very skewed f(X) and small n its
#   coverage is below 95%.
# Follow-ups
#   - "Optimal proposal?": q*(x) proportional to |f(x)| p(x) (zero variance for f >= 0) -- not
#     usable directly (it needs the answer) but it tells you where to put the samples.
#   - "Off-policy RL?": the weights are products of policy ratios pi(a|s) / mu(a|s) along a
#     trajectory: variance explodes with the horizon, hence clipping (PPO, V-trace, Retrace).
#   - "Control variates?": estimate E[f - c (g - E g)] with g correlated with f and E g known;
#     the optimal c = Cov(f, g) / Var(g) (baselines in REINFORCE are exactly this).
# Related: np18 (sampling), np19 (Gaussian log-densities), np20 (EM).
# <<< HIDE
