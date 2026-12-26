"""np24 · KL Divergence Between Continuous Densities, Numerically  (medium · 25 min)

Skills: trapezoid quadrature in log space, 0 log 0 = 0, Monte Carlo with an error bar    Similar: torch.distributions.kl_divergence
Why it matters: KL sits under maximum likelihood, VAEs and variational inference, the KL penalty of
RLHF/GRPO, and many uncertainty and OoD scores, so "code it, then interpret it" makes a natural
maths-flavoured coding question: one candidate report on interviewing.io lists "implement KL
divergence for continuous distributions" among OpenAI's coding questions. What is being checked is
numerics (log space, zero-density regions, infinite KL) and whether you know what each direction does.

Problem
-------
KL(p || q) = integral p(x) (log p(x) - log q(x)) dx for 1-D densities p and q. Each density is given
as a vectorised log-density function, x (N,) -> (N,), which returns -inf where the density is 0.

  * gaussian_kl(mu0, s0, mu1, s1) -> float
        Closed form of KL(N(mu0, s0^2) || N(mu1, s1^2)). s0 and s1 are standard deviations (> 0):
            log(s1 / s0) + (s0^2 + (mu0 - mu1)^2) / (2 s1^2) - 1/2
        Used to check the two numerical estimators below.
  * kl_quadrature(log_p, log_q, lo, hi, n) -> float
        Trapezoid rule on the grid x = linspace(lo, hi, n) (n equally spaced points, both ends
        included) applied to f(x) = p(x) (log p(x) - log q(x)), where p(x) = exp(log_p(x)).
          - Work from the log-densities: never form p / q or log(q) of an underflowed q. For two
            Gaussians 50 standard deviations apart, q(x) = exp(-1250) is exactly 0.0 in float64,
            yet log q(x) = -1250 is a perfectly good number.
          - f(x) = 0 wherever p(x) == 0 (the convention 0 log 0 = 0), even where q(x) is 0 too.
          - If some grid point has p(x) > 0 and log_q(x) = -inf, the KL is infinite: return np.inf.
        The result is the integral over [lo, hi] only, and p is not renormalised. If q has lighter
        tails than p (p Cauchy, q Gaussian) the true KL is +inf, yet every finite window gives a
        finite number. The function does not try to detect this; the tell is that its value keeps
        growing as [lo, hi] widens instead of converging.
  * kl_monte_carlo(sample_p, log_p, log_q, n, rng) -> (estimate, stderr)
        Draw x = sample_p(n, rng) exactly once (it returns an (n,) array of samples from p), form
        the log-ratios r = log_p(x) - log_q(x), and return (mean of r, std(r, ddof=1) / sqrt(n))
        as two floats.

Examples
--------
    log_n01 = lambda x: -0.5 * x**2 - 0.5 * np.log(2 * np.pi)                             # N(0, 1)
    log_n12 = lambda x: -0.5 * ((x - 1) / 2) ** 2 - np.log(2.0) - 0.5 * np.log(2 * np.pi)  # N(1, 2^2)
    log_u01 = lambda x: np.where((x >= 0) & (x <= 1), 0.0, -np.inf)                        # U(0, 1)
    log_u = lambda x: np.where((x >= -1) & (x <= 2), -np.log(3.0), -np.inf)                # U(-1, 2)
    log_cauchy = lambda x: -np.log(np.pi * (1 + x**2))

    gaussian_kl(0, 1, 0, 2)                         -> 0.3181   = log 2 + 1/8 - 1/2
    gaussian_kl(0, 2, 0, 1)                         -> 0.8069   = -log 2 + 2 - 1/2   (not symmetric)
    kl_quadrature(log_n01, log_n12, -12, 12, 2001)  -> 0.4431   = gaussian_kl(0, 1, 1, 2)
    kl_quadrature(log_u01, log_u, -3, 3, 6001)      -> 1.0997   (exact log 3 = 1.0986; outside [-1, 2]
                                                                 both densities are 0: 0 log 0 = 0)
    kl_quadrature(log_u, log_u01, -3, 3, 6001)      -> inf      (q = 0 on [-1, 0) where p > 0)
    kl_quadrature(log_cauchy, log_n01, -1e3, 1e3, 200_001)  -> about 316    (true KL is +inf: the
    kl_quadrature(log_cauchy, log_n01, -1e4, 1e4, 200_001)  -> about 3181    value grows with the window)
    kl_monte_carlo(lambda n, r: r.standard_normal(n), log_n01, log_n12, 100_000, np.random.default_rng(0))
                                                    -> (about 0.443, about 0.0019)

Aim for
-------
Vectorised, O(n) density evaluations, no Python loops. Say out loud which direction of KL you are
computing, why you stay in log space, and how large the error of each estimator is.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

LogDensity = Callable[[np.ndarray], np.ndarray]  # x (N,) -> log p(x) (N,), -inf where p(x) = 0
Sampler = Callable[[int, np.random.Generator], np.ndarray]  # (n, rng) -> n samples, shape (n,)

# >>> HIDE
HINTS = [
    "gaussian_kl is E_p[log p(x) - log q(x)] with p = N(mu0, s0^2). You only need E_p[(x - mu0)^2] = s0^2 "
    "and E_p[(x - mu1)^2] = s0^2 + (mu0 - mu1)^2. Watch standard deviation (s) versus variance (s^2).",
    "Quadrature: x = np.linspace(lo, hi, n); evaluate lp = log_p(x) and lq = log_q(x) once. p = np.exp(lp) "
    "is safe (exp(-inf) = 0 exactly), but never compute log(p / q): q underflows to 0 long before log q "
    "stops being an ordinary number.",
    "0 log 0: build f = np.zeros_like(x), keep = p > 0, then f[keep] = p[keep] * (lp[keep] - lq[keep]). "
    "Masking BEFORE subtracting avoids -inf - (-inf) = nan and 0 * inf = nan. If f contains +inf, return "
    "np.inf; otherwise the trapezoid is dx * (f.sum() - (f[0] + f[-1]) / 2) (or np.trapezoid(f, x)).",
    "Monte Carlo: x = sample_p(n, rng); r = log_p(x) - log_q(x); return r.mean() and "
    "r.std(ddof=1) / np.sqrt(n), both as float.",
]
# <<< HIDE


def gaussian_kl(mu0: float, s0: float, mu1: float, s1: float) -> float:
    # >>> SOLUTION
    # E_p[log p] = -log s0 - 1/2 log(2 pi) - 1/2;  E_p[log q] = -log s1 - 1/2 log(2 pi) - E_p[(x - mu1)^2] / (2 s1^2)
    return float(np.log(s1 / s0) + (s0**2 + (mu0 - mu1) ** 2) / (2.0 * s1**2) - 0.5)
    # <<< SOLUTION


def kl_quadrature(log_p: LogDensity, log_q: LogDensity, lo: float, hi: float, n: int) -> float:
    # >>> SOLUTION
    x = np.linspace(lo, hi, n)
    lp = np.asarray(log_p(x), dtype=np.float64)
    lq = np.asarray(log_q(x), dtype=np.float64)
    p = np.exp(lp)  # exp(-inf) = 0 and exp(-1000) = 0: harmless, p is only a weight here
    f = np.zeros_like(x)
    keep = p > 0  # 0 log 0 = 0: points with p = 0 contribute nothing, whatever q is
    f[keep] = p[keep] * (lp[keep] - lq[keep])  # the log-ratio comes from log-densities, never from p / q
    if np.any(np.isposinf(f)):  # p > 0 but q = 0: q cannot explain an outcome that p produces
        return float("inf")
    dx = (hi - lo) / (n - 1)
    return float(dx * (f.sum() - 0.5 * (f[0] + f[-1])))  # trapezoid: endpoints get half weight
    # <<< SOLUTION


def kl_monte_carlo(
    sample_p: Sampler, log_p: LogDensity, log_q: LogDensity, n: int, rng: np.random.Generator
) -> tuple[float, float]:
    # >>> SOLUTION
    x = sample_p(n, rng)
    r = np.asarray(log_p(x), dtype=np.float64) - np.asarray(log_q(x), dtype=np.float64)
    # Unbiased for KL(p || q) because x ~ p. A single r can be negative; only the mean is >= 0.
    return float(r.mean()), float(r.std(ddof=1) / np.sqrt(n))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(n) density evaluations for both estimators. Quadrature error has two parts. The trapezoid
#   error is O(dx^2) for a smooth integrand, but only O(dx) at a jump (the uniform example is off by
#   about dx * log 3, from the two half-cells at the edges of the support). The truncation error is the
#   mass of p(log p - log q) outside [lo, hi], which you control by widening the window. Monte Carlo
#   error is sd(r) / sqrt(n) with r = log p(X) - log q(X), and it does not depend on smoothness.
# * Three numerical traps, all from leaving log space or ignoring zeros:
#     - p * log(p / q) with q underflowed to 0 gives inf for two Gaussians 50 sd apart; the KL is 1250.
#     - p * (lp - lq) without a mask: where p = q = 0 you get 0 * (-inf - (-inf)) = 0 * nan = nan, and
#       where p = 0 < q you get 0 * (-inf) = nan. Mask on p > 0 before subtracting.
#     - Masking on lp > -inf instead of p > 0 is almost right, but if log p = -800 (p underflows to 0)
#       and q = 0 there, 0 * inf = nan again. Masking on p > 0 treats an underflowed p as exactly 0,
#       i.e. it ignores regions whose probability mass float64 cannot represent anyway.
# * Infinite KL comes in two kinds. (1) Support mismatch: q = 0 somewhere p > 0; the grid sees it
#   directly and we return inf. (2) Tails: q > 0 everywhere but decays much faster than p, e.g.
#   KL(Cauchy || N(0, 1)) = E_Cauchy[x^2 / 2] + const = inf. On [-L, L] the integral is about
#   L / pi + const, finite for every L, so the only symptom is non-convergence as L grows. Monte
#   Carlo is worse here: r has infinite variance, so the estimate is dominated by a few huge samples
#   and the reported stderr is itself unreliable. Always ask "does q have heavier tails than p?".
# * Forward vs reverse KL (the follow-up you will get). Fitting q to p:
#     - min_q KL(p || q) (forward, "inclusive") = maximum likelihood on samples from p. q is punished
#       wherever p > 0 but q ~ 0, so q spreads to cover every mode: mode covering, often too wide.
#     - min_q KL(q || p) (reverse, "exclusive") = variational inference, the ELBO. q is punished
#       wherever q > 0 but p ~ 0, so q hides inside one mode: mode seeking, zero forcing,
#       overconfident. This is why mean-field VI underestimates posterior variance, a point worth
#       making from the uncertainty-estimation side.
#   Numbers: gaussian_kl(0, 2, 0, 1) = 0.807 (q too narrow to cover p) but gaussian_kl(0, 1, 0, 2) =
#   0.318 (q too wide). In KL(p || q), log p/q blows up where p has mass and q has little, so a q
#   that misses part of p costs more than a q that wastes mass.
# * Why Monte Carlo is the only option in high dimension: a grid with k points per axis needs k^D
#   evaluations, so for N evaluations the trapezoid error is O(N^(-2/D)), which loses to Monte Carlo
#   beyond D = 4. The Monte Carlo error is sd(r) / sqrt(N) in any dimension, and it only needs samples
#   from p and pointwise log-densities (which a VAE, a normalising flow or an LM gives you). Caveat:
#   sd(r) must be finite and not huge; it grows with D (like sqrt(D) for product distributions, while
#   the KL grows like D) and explodes when q has lighter tails than p.
# * Follow-ups
#   - "Is the Monte Carlo estimate non-negative?" Only in expectation (it equals KL >= 0, Gibbs'
#     inequality). A single log-ratio can be negative, and with small n so can the mean when p ~ q. Schulman's "k3" estimator
#     (w - 1) - log w with w = q(x) / p(x) is also unbiased, is >= 0 for every sample, and has lower
#     variance when p ~ q; it is the KL penalty to the reference policy in GRPO.
#   - "What if log p is only known up to a constant (energy model, unnormalised posterior)?" Then you
#     get KL + const. That is why VI maximises the ELBO = log Z - KL(q || p) instead.
#   - "Only samples from both, no densities?" Estimate the density ratio with a classifier (logit =
#     log p/q, the trick behind GAN and noise-contrastive estimators) or use kNN estimators
#     (Kozachenko-Leonenko style). Both are biased in high dimension.
#   - "KL vs the Epps-Pulley / SIGReg statistic (np22)?" KL compares densities; it is asymmetric,
#     unbounded, invariant to invertible reparametrisations of x, and needs a density (or a ratio).
#     Epps-Pulley is a weighted L2 distance between characteristic functions: symmetric, bounded,
#     finite for any pair of distributions (including a collapsed embedding with no density, where
#     KL to a Gaussian is +inf and gives no gradient), and estimated from samples alone at O(N K)
#     cost. The price is sensitivity mostly to low frequencies (location, scale, coarse shape) rather
#     than to tails. By the data-processing inequality, the KL between 1-D projections is at most the
#     full KL, so one slice can only under-report a mismatch; SIGReg compensates by testing many
#     random directions (Cramer-Wold).
#   - Identities worth knowing: cross-entropy H(p, q) = H(p) + KL(p || q); mutual information
#     I(X; Y) = KL(p(x, y) || p(x) p(y)); Pinsker: TV(p, q) <= sqrt(KL(p || q) / 2).
# Related: np19 (multivariate Gaussian KL via Cholesky), np21 (Monte Carlo error bars, importance
# sampling), np22 (Epps-Pulley), np02 (log-space numerics).
# <<< HIDE
