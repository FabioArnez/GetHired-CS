import math
from statistics import NormalDist

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)

Z95 = NormalDist().inv_cdf(0.975)


def binom_pmf(k, n, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def exact_coverage(interval_fn, n, p):
    """Probability, over k ~ Binomial(n, p), that the interval built from k contains p."""
    total = 0.0
    for k in range(n + 1):
        lo, hi = interval_fn(k, n)
        total += binom_pmf(k, n, p) * (lo <= p <= hi)
    return total


def wald(k, n, z=Z95):
    p = k / n
    h = z * math.sqrt(p * (1 - p) / n)
    return p - h, p + h


def test_docstring_examples():
    lo, hi = m.wilson_interval(0, 10)
    assert lo == pytest.approx(0.0, abs=1e-12) and hi == pytest.approx(Z95**2 / (10 + Z95**2))
    assert m.episodes_needed(0.5, 0.05) == 385
    assert m.bootstrap_ci(np.ones(50), rng=np.random.default_rng(0)) == (1.0, 1.0)
    x = np.random.default_rng(1).integers(0, 2, 40)
    assert m.paired_bootstrap_diff_ci(x, x, rng=np.random.default_rng(0)) == (0.0, 0.0)


@pytest.mark.parametrize("k,n", [(1, 10), (5, 10), (9, 10), (13, 40), (81, 263), (199, 200)])
@pytest.mark.parametrize("alpha", [0.05, 0.1])
def test_wilson_inverts_the_score_test(k, n, alpha):
    # The Wilson endpoints are the roots in p0 of (p - p0)^2 = z^2 p0 (1 - p0) / n.
    z = NormalDist().inv_cdf(1 - alpha / 2)
    p = k / n
    roots = np.sort(np.roots([1 + z**2 / n, -(2 * p + z**2 / n), p**2]).real)
    np.testing.assert_allclose(m.wilson_interval(k, n, alpha), roots, rtol=1e-9)


def test_wilson_boundaries_and_symmetry():
    lo, hi = m.wilson_interval(20, 20)
    assert hi == pytest.approx(1.0) and lo < 1.0
    for k in range(0, 11):
        lo, hi = m.wilson_interval(k, 10)
        lo2, hi2 = m.wilson_interval(10 - k, 10)
        assert 0.0 <= lo <= k / 10 <= hi <= 1.0
        np.testing.assert_allclose([lo, hi], [1 - hi2, 1 - lo2], atol=1e-12)


def test_wilson_covers_better_than_wald():
    for n, p in [(50, 0.1), (30, 0.9), (100, 0.03)]:
        cov_wilson = exact_coverage(m.wilson_interval, n, p)
        cov_wald = exact_coverage(wald, n, p)
        assert cov_wilson > 0.92, f"Wilson exact coverage at n={n}, p={p}: {cov_wilson:.3f}"
        assert cov_wilson > cov_wald, f"n={n}, p={p}: Wilson {cov_wilson:.3f} vs Wald {cov_wald:.3f}"


def test_episodes_needed():
    assert m.episodes_needed(0.9, 0.02) == math.ceil(Z95**2 * 0.09 / 0.02**2) == 865
    assert m.episodes_needed(0.5, 0.05, alpha=0.1) < 385
    assert m.episodes_needed(1.0, 0.05) == 1
    for p, h in [(0.5, 0.05), (0.7, 0.03), (0.95, 0.01)]:
        n = m.episodes_needed(p, h)
        assert isinstance(n, int)
        assert Z95 * math.sqrt(p * (1 - p) / n) <= h < Z95 * math.sqrt(p * (1 - p) / (n - 1)), "smallest such n"


def test_bootstrap_matches_the_normal_approximation():
    x = np.r_[np.ones(200), np.zeros(200)]  # p = 0.5, n = 400: se = 0.025
    lo, hi = m.bootstrap_ci(x, alpha=0.05, n_boot=20000, rng=np.random.default_rng(2))
    assert isinstance(lo, float) and isinstance(hi, float)
    assert abs(lo - (0.5 - Z95 * 0.025)) < 0.004 and abs(hi - (0.5 + Z95 * 0.025)) < 0.004, (
        f"got ({lo:.4f}, {hi:.4f}), expected about 0.5 +- 0.049: use the alpha/2 and 1 - alpha/2 quantiles"
    )


def test_bootstrap_coverage_in_repeated_experiments():
    rng = np.random.default_rng(3)
    p, n, hits = 0.3, 80, 0
    for _ in range(300):
        x = (rng.random(n) < p).astype(float)
        lo, hi = m.bootstrap_ci(x, alpha=0.05, n_boot=1000, rng=rng)
        hits += lo <= p <= hi
    assert 0.88 <= hits / 300 <= 0.99, f"95% bootstrap CI covered the truth in {hits}/300 experiments"


def test_bootstrap_width_shrinks_like_one_over_sqrt_n():
    rng = np.random.default_rng(4)
    small = (rng.random(100) < 0.6).astype(float)
    large = (rng.random(400) < 0.6).astype(float)
    w_small = np.subtract(*m.bootstrap_ci(small, rng=rng)[::-1])
    w_large = np.subtract(*m.bootstrap_ci(large, rng=rng)[::-1])
    assert 0.35 < w_large / w_small < 0.65, f"4x the data should halve the width: ratio {w_large / w_small:.2f}"


def unpaired_diff_ci(a, b, rng, n_boot=2000, alpha=0.05):
    ia = rng.integers(0, len(a), size=(n_boot, len(a)))
    ib = rng.integers(0, len(b), size=(n_boot, len(b)))
    return np.quantile(a[ia].mean(1) - b[ib].mean(1), [alpha / 2, 1 - alpha / 2])


def test_paired_ci_is_narrower_for_correlated_outcomes():
    rng = np.random.default_rng(5)
    difficulty = rng.random(300)  # shared per-episode difficulty: both methods fail on hard episodes
    a = (difficulty < 0.75).astype(float)  # method A: 75% success
    b = (difficulty < 0.65).astype(float)  # method B: 65% success, on a subset of A's successes
    lo, hi = m.paired_bootstrap_diff_ci(a, b, rng=np.random.default_rng(6))
    ulo, uhi = unpaired_diff_ci(a, b, np.random.default_rng(6))
    assert lo > 0, f"paired CI ({lo:.3f}, {hi:.3f}) should exclude 0: A wins on every differing episode"
    assert (hi - lo) < 0.7 * (uhi - ulo), f"paired width {hi - lo:.3f} vs unpaired {uhi - ulo:.3f}"
    assert lo <= a.mean() - b.mean() <= hi


def test_paired_ci_sign_convention():
    rng = np.random.default_rng(7)
    a = (rng.random(200) < 0.2).astype(float)
    b = (rng.random(200) < 0.8).astype(float)
    lo, hi = m.paired_bootstrap_diff_ci(a, b, rng=rng)
    assert hi < 0, "the interval is for mean(a) - mean(b)"
