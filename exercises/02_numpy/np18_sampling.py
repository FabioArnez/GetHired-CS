"""np18 · Sampling: Inverse CDF, Categorical, Gumbel-Max, Box–Muller  (medium · 25 min)

Skills: uniforms to other distributions, cumsum + searchsorted, Gumbel-max    Similar: Devroye, Non-Uniform Random Variates
Why it matters: sampling sits under every generative model, every RL policy and every Monte Carlo
estimate. "Sample from a categorical / a Gaussian using only uniforms" is a common quick question,
and Gumbel-max leads straight into Gumbel-softmax, top-k sampling and reparameterization.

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
Vectorized: no Python loop over samples. Know which uniform endpoint each formula can hit.
"""

from __future__ import annotations

import numpy as np


def sample_exponential(rate: float, n: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def sample_categorical(probs: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def gumbel_max(logits: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def box_muller(n: int, rng: np.random.Generator) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
