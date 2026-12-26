import math

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


class UniformOnly:
    """A random generator that only offers uniforms (so rng.normal, rng.choice, ... are unavailable)."""

    def __init__(self, seed):
        self._g = np.random.default_rng(seed)

    def random(self, size=None):
        return self._g.random(size)

    def uniform(self, low=0.0, high=1.0, size=None):
        return self._g.uniform(low, high, size)


class AlwaysZero(UniformOnly):
    """Every uniform draw is exactly 0.0 (a legal, if unlucky, output of rng.random)."""

    def __init__(self):
        pass

    def random(self, size=None):
        return 0.0 if size is None else np.zeros(size)

    def uniform(self, low=0.0, high=1.0, size=None):
        return low + (high - low) * self.random(size)


def ks_distance(samples, cdf):
    """Kolmogorov-Smirnov distance between the empirical CDF of samples and a vectorized cdf."""
    x = np.sort(samples)
    n = len(x)
    F = cdf(x)
    return max(np.max(np.arange(1, n + 1) / n - F), np.max(F - np.arange(n) / n))


def normal_cdf(x):
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


def test_exponential_moments_and_cdf():
    n, rate = 200_000, 2.5
    x = m.sample_exponential(rate, n, UniformOnly(0))
    assert x.shape == (n,), f"expected shape ({n},), got {x.shape}"
    assert np.all(x >= 0), "exponential samples must be non-negative"
    se = (1 / rate) / math.sqrt(n)
    assert abs(x.mean() - 1 / rate) < 6 * se, f"mean {x.mean():.4f}, expected {1 / rate} (did you divide by rate?)"
    assert abs(x.var() - 1 / rate**2) < 0.01, f"variance {x.var():.4f}, expected {1 / rate**2}"
    d = ks_distance(x, lambda t: 1 - np.exp(-rate * t))
    assert d < 0.01, f"KS distance to the Exp({rate}) CDF is {d:.4f}"


def test_categorical_frequencies_and_zero_probability():
    probs = np.array([0.1, 0.0, 0.6, 0.3, 0.0])
    n = 100_000
    s = m.sample_categorical(probs, n, UniformOnly(1))
    assert s.shape == (n,) and np.issubdtype(s.dtype, np.integer), f"need an int array of shape ({n},)"
    assert s.min() >= 0 and s.max() < len(probs), "category index out of range"
    freq = np.bincount(s, minlength=len(probs)) / n
    tol = 6 * np.sqrt(probs * (1 - probs) / n) + 1e-12
    assert np.all(np.abs(freq - probs) <= tol), f"frequencies {np.round(freq, 4)}, expected {probs}"
    assert freq[1] == 0 and freq[4] == 0, "categories with probability 0 were sampled"


def test_categorical_single_category_and_uniform_zero():
    assert np.all(m.sample_categorical(np.array([1.0]), 10, UniformOnly(2)) == 0)
    got = m.sample_categorical(np.array([0.0, 0.5, 0.5]), 4, AlwaysZero())
    assert np.all(got == 1), f"a uniform of exactly 0 gave category {got}: probability-0 category 0 was returned (side='right')"


def softmax(z):
    z = z - np.max(z)
    e = np.exp(z)
    return e / e.sum()


def test_gumbel_max_frequencies():
    logits = np.array([1.0, 2.0, -np.inf, 0.5])
    n = 100_000
    s = m.gumbel_max(logits, n, UniformOnly(3))
    assert s.shape == (n,) and np.issubdtype(s.dtype, np.integer), f"need an int array of shape ({n},)"
    p = softmax(logits)
    freq = np.bincount(s, minlength=4) / n
    tol = 6 * np.sqrt(p * (1 - p) / n) + 1e-12
    assert np.all(np.abs(freq - p) <= tol), f"frequencies {np.round(freq, 4)}, expected softmax {np.round(p, 4)}"
    assert freq[2] == 0, "a -inf logit (probability 0) was sampled"


def test_gumbel_max_large_logits():
    s = m.gumbel_max(np.array([1000.0, 1001.0]), 50_000, UniformOnly(4))
    freq1 = np.mean(s == 1)
    p1 = 1 / (1 + math.exp(-1))
    assert abs(freq1 - p1) < 6 * math.sqrt(p1 * (1 - p1) / 50_000), f"P(1) = {freq1:.4f}, expected {p1:.4f}"


def test_gumbel_max_uniform_zero():
    got = m.gumbel_max(np.array([-np.inf, 0.0, 1.0]), 3, AlwaysZero())
    assert np.all(got != 0), "all-zero uniforms returned the -inf category: keep U strictly inside (0, 1)"


def test_box_muller_is_standard_normal():
    n = 100_001  # odd on purpose
    z = m.box_muller(n, UniformOnly(5))
    assert z.shape == (n,), f"box_muller({n}) returned shape {z.shape}"
    assert abs(z.mean()) < 6 / math.sqrt(n), f"mean {z.mean():.4f}, expected 0"
    assert abs(z.var() - 1) < 6 * math.sqrt(2 / n), f"variance {z.var():.4f}, expected 1"
    assert abs(np.mean(z**4) - 3) < 0.2, f"E[z^4] = {np.mean(z ** 4):.3f}, expected 3"
    inside = np.mean(np.abs(z) < 1)
    assert abs(inside - 0.682689) < 0.01, f"P(|z| < 1) = {inside:.4f}, expected 0.6827"
    d = ks_distance(z, normal_cdf)
    assert d < 0.01, f"KS distance to N(0, 1) is {d:.4f}"


def test_box_muller_samples_are_uncorrelated():
    z = m.box_muller(100_000, UniformOnly(6))
    lag1 = np.corrcoef(z[:-1], z[1:])[0, 1]
    halves = np.corrcoef(z[:50_000], z[50_000:])[0, 1]
    assert abs(lag1) < 0.02 and abs(halves) < 0.02, f"correlations {lag1:.3f}, {halves:.3f}: samples look dependent"
    assert len(m.box_muller(1, UniformOnly(7))) == 1


def test_uniform_zero_never_gives_inf_or_nan():
    x = m.sample_exponential(1.0, 3, AlwaysZero())
    assert np.all(np.isfinite(x)), f"sample_exponential gave {x} for U = 0: use log(1 - U)"
    z = m.box_muller(4, AlwaysZero())
    assert np.all(np.isfinite(z)), f"box_muller gave {z} for U = 0: log(0) = -inf; use 1 - U"


def test_same_seed_same_samples():
    a = m.sample_categorical(np.array([0.5, 0.5]), 20, UniformOnly(8))
    b = m.sample_categorical(np.array([0.5, 0.5]), 20, UniformOnly(8))
    np.testing.assert_array_equal(a, b)
    np.testing.assert_array_equal(m.box_muller(9, UniformOnly(9)), m.box_muller(9, UniformOnly(9)))
