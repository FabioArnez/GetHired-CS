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


def gaussian_kl(mu0: float, s0: float, mu1: float, s1: float) -> float:
    # TODO: your code here
    raise NotImplementedError


def kl_quadrature(log_p: LogDensity, log_q: LogDensity, lo: float, hi: float, n: int) -> float:
    # TODO: your code here
    raise NotImplementedError


def kl_monte_carlo(
    sample_p: Sampler, log_p: LogDensity, log_q: LogDensity, n: int, rng: np.random.Generator
) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError
