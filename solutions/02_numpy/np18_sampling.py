"""np18 · Sampling: Inverse CDF, Categorical, Gumbel-Max, Box–Muller  (medium · 25 min)

Skills: uniforms to other distributions, cumsum + searchsorted, Gumbel-max    Similar: Devroye, Non-Uniform Random Variates
Why it matters: sampling sits under every generative model, every RL policy and every Monte Carlo
estimate. "Sample from a categorical / a Gaussian using only uniforms" is a common quick question,
and Gumbel-max leads straight into Gumbel-softmax, top-k sampling and reparameterisation.

Problem
-------
Use only uniforms as the source of randomness: `rng.random(size)` (values in [0, 1)) or
`rng.uniform(low, high, size)`. Do not call rng.exponential, rng.choice, rng.normal, rng.gumbel,
etc.; the tests pass an object that only offers `random` and `uniform`.
Note that 0.0 is a possible draw: a uniform of exactly 0.0 must never produce inf / nan or a
zero-probability category (the tests check this with a generator that always returns 0.0).

  * sample_exponential(rate, n, rng) -> (n,) float
        Exp(rate) (mean 1 / rate) by inverting the CDF F(x) = 1 - exp(-rate * x).
  * sample_categorical(probs, n, rng) -> (n,) int64 in [0, K)
        probs (K,) non-negative, summing to 1. One uniform per sample, cumsum + np.searchsorted.
        A category with probability 0 must never be returned.
  * gumbel_max(logits, n, rng) -> (n,) int64
        n samples from softmax(logits) via argmax(logits + Gumbel noise), with the noise
        G = -log(-log(U)). logits (K,) may contain -inf (probability 0) and may be large (1e3).
  * box_muller(n, rng) -> (n,) float
        n independent N(0, 1) samples. Each pair of uniforms (u1, u2) gives two normals:
        r = sqrt(-2 log u1), z1 = r cos(2 pi u2), z2 = r sin(2 pi u2). n may be odd.

Examples
--------
    rng = np.random.default_rng(0)
    sample_exponential(2.0, 100_000, rng).mean()                 -> about 0.5
    np.bincount(sample_categorical(np.array([0.2, 0.0, 0.8]), 100_000, rng)) / 1e5
                                                                 -> about [0.2, 0.0, 0.8]
    box_muller(5, rng).shape                                     -> (5,)

Aim for
-------
Vectorised: no Python loop over samples. Know which uniform endpoint each formula can hit.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Inverse CDF: if U ~ Uniform(0, 1) then F^{-1}(U) has CDF F. Solve u = 1 - exp(-rate x) for x. "
    "1 - U lies in (0, 1], so log(1 - U) is always finite.",
    "Categorical: cdf = np.cumsum(probs); category k owns the interval [cdf[k-1], cdf[k]). "
    "np.searchsorted(cdf, u, side='right') returns exactly that k (and skips empty intervals). "
    "Guard against cdf[-1] being 0.9999999 with np.minimum(k, K - 1) or by scaling u by cdf[-1].",
    "Gumbel-max: U of shape (n, K), clipped away from 0 (np.maximum(U, np.finfo(float).tiny)); "
    "G = -np.log(-np.log(U)); return np.argmax(logits + G, axis=1). No exp, so large logits are fine.",
    "Box-Muller: draw m = (n + 1) // 2 pairs; use u1 = 1 - rng.random(m) so log(u1) is finite; "
    "concatenate the cos and sin halves and cut to n.",
]
# <<< HIDE


def sample_exponential(rate: float, n: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    u = rng.random(n)  # [0, 1)
    return -np.log1p(-u) / rate  # = -log(1 - u) / rate; 1 - u in (0, 1] -> finite, >= 0
    # <<< SOLUTION


def sample_categorical(probs: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    probs = np.asarray(probs, dtype=np.float64)
    cdf = np.cumsum(probs)
    u = rng.random(n) * cdf[-1]  # scale: robust to probs summing to 1 - 1e-16
    # side="right": u in [cdf[k-1], cdf[k]) -> k. Empty intervals (p_k = 0) are never hit,
    # even for u = 0 exactly (side="left" would return a zero-probability category 0 there).
    idx = np.searchsorted(cdf, u, side="right")
    return np.minimum(idx, len(probs) - 1).astype(np.int64)
    # <<< SOLUTION


def gumbel_max(logits: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    logits = np.asarray(logits, dtype=np.float64)
    u = np.maximum(rng.random((n, logits.shape[0])), np.finfo(np.float64).tiny)  # u in (0, 1)
    g = -np.log(-np.log(u))  # standard Gumbel noise
    return np.argmax(logits + g, axis=1).astype(np.int64)  # -inf logits can never win
    # <<< SOLUTION


def box_muller(n: int, rng: np.random.Generator) -> np.ndarray:
    # >>> SOLUTION
    m = (n + 1) // 2  # number of pairs
    u1 = 1.0 - rng.random(m)  # (0, 1]: log(u1) is finite
    u2 = rng.random(m)
    r = np.sqrt(-2.0 * np.log(u1))
    theta = 2.0 * np.pi * u2
    return np.concatenate([r * np.cos(theta), r * np.sin(theta)])[:n]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(n) for exponential and Box-Muller, O(K + n log K) for categorical (binary search),
#   O(n K) for Gumbel-max (noise for every category of every sample).
# * Inverse CDF works for any distribution with an invertible CDF (Exponential, Cauchy, Laplace,
#   Weibull...). For discrete distributions the "inverse" is the searchsorted step.
# * Why Gumbel-max works: argmax_k (l_k + G_k) = k with probability exp(l_k) / sum_j exp(l_j).
#   Equivalently: -log(-log U) = -log E with E ~ Exp(1); argmax (l_k - log E_k) = argmin E_k / exp(l_k),
#   and the minimum of independent exponentials with rates exp(l_k) is attained at k with
#   probability rate_k / sum of rates.
# * Why Box-Muller works: for two independent N(0, 1), the squared radius R^2 is Exp(1/2) (chi-square
#   with 2 dof) and the angle is uniform and independent of R. So R = sqrt(-2 log U1) (inverse CDF of
#   Exp(1/2)), angle = 2 pi U2. The polar (Marsaglia) variant avoids sin/cos with rejection.
# * Uniform endpoints: rng.random is in [0, 1). -log(U) with U = 0 is inf, -log(1 - U) is never.
#   searchsorted side='left' with u = 0 returns index 0 even when p_0 = 0.
# Follow-ups
#   - "Sample from a categorical many times with K huge?": alias method (O(K) setup, O(1) per
#     sample), or Gumbel-top-k for k samples without replacement: take the k largest l + G.
#   - "Gumbel-softmax / Concrete?": replace argmax by softmax((l + G) / tau): a differentiable
#     relaxation for discrete latents; tau -> 0 recovers one-hot samples.
#   - "Reparameterisation trick?": z = mu + sigma * eps with eps ~ N(0, 1): the randomness does not
#     depend on the parameters, so gradients flow through mu and sigma (VAEs, stochastic policies).
#   - "Temperature / top-k / top-p sampling in LLMs?": scale logits by 1/T, or set logits outside the
#     top-k (or outside the smallest set with mass p) to -inf, then sample.
#   - "Sample from a multivariate normal?": z = mu + L eps with L the Cholesky factor of Sigma (np19).
# Related: np19 (Gaussians), np21 (Monte Carlo).
# <<< HIDE
