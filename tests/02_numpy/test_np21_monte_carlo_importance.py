import math

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def normal_tail(a):
    return 0.5 * math.erfc(a / math.sqrt(2.0))


def std_normal(n, rng):
    return rng.standard_normal(n)


def test_mc_estimate_of_second_moment():
    n = 100_000
    mean, se, (lo, hi) = m.mc_estimate(lambda x: x**2, std_normal, n, np.random.default_rng(0))
    assert abs(se - math.sqrt(2.0 / n)) < 0.1 * math.sqrt(2.0 / n), f"stderr {se:.5f}, expected about sqrt(2/n) = {math.sqrt(2 / n):.5f}"
    assert abs(mean - 1.0) < 5 * se, f"E[X^2] estimate {mean:.4f}, expected 1"
    assert abs((lo + hi) / 2 - mean) < 1e-12, "the interval must be centered on the estimate"
    assert abs((hi - lo) - 2 * 1.96 * se) < 1e-3 * se, f"95% interval width {hi - lo:.5f}, expected 2 * 1.96 * stderr"
    assert lo < 1.0 < hi


def test_mc_stderr_uses_sample_std_with_ddof_1():
    values = np.array([1.0, 2.0, 3.0, 4.0])
    mean, se, _ = m.mc_estimate(lambda x: x, lambda n, rng: values[:n], 4, np.random.default_rng(0))
    assert mean == 2.5
    assert abs(se - np.std(values, ddof=1) / 2.0) < 1e-12, f"stderr {se}, expected std(ddof=1) / sqrt(n) = {np.std(values, ddof=1) / 2}"


def test_confidence_interval_coverage():
    rng = np.random.default_rng(1)
    covered = 0
    reps = 400
    for _ in range(reps):
        _, _, (lo, hi) = m.mc_estimate(lambda x: x, lambda n, r: r.uniform(size=n), 60, rng)
        covered += lo <= 0.5 <= hi
    assert 0.9 <= covered / reps <= 0.99, f"95% intervals covered the truth {covered}/{reps} times"


def test_plain_tail_probability():
    n = 100_000
    est, se = m.tail_prob_plain(1.0, n, np.random.default_rng(2))
    p = normal_tail(1.0)
    assert abs(se - math.sqrt(p * (1 - p) / n)) < 0.05 * se, f"stderr {se:.2e}, expected about sqrt(p(1-p)/n)"
    assert abs(est - p) < 5 * se, f"P(X > 1) estimate {est:.5f}, expected {p:.5f}"


def test_importance_sampling_tail_at_4():
    p = normal_tail(4.0)  # 3.167e-5
    n = 10_000
    est, se = m.tail_prob_is(4.0, n, np.random.default_rng(3))
    assert abs(est - p) < 5 * se, f"IS estimate {est:.4e} +- {se:.1e}, exact {p:.4e}"
    assert abs(est - p) < 0.1 * p, f"IS estimate {est:.4e} is more than 10% off the exact {p:.4e}"
    plain_se = math.sqrt(p * (1 - p) / n)  # the best plain Monte Carlo can do with the same n
    assert se < plain_se / 20, f"IS stderr {se:.2e} should be far below plain MC's {plain_se:.2e}"


def test_importance_sampling_with_other_shifts():
    p = normal_tail(4.0)
    for shift in (3.0, 4.5):
        est, se = m.tail_prob_is(4.0, 20_000, np.random.default_rng(4), shift=shift)
        assert abs(est - p) < 5 * se and abs(est - p) < 0.15 * p, (
            f"shift={shift}: estimate {est:.4e} +- {se:.1e}, exact {p:.4e} (the weight must use the shift)"
        )
    est, se = m.tail_prob_is(2.0, 20_000, np.random.default_rng(5))
    assert abs(est - normal_tail(2.0)) < 5 * se, f"P(X > 2): {est:.5f} vs exact {normal_tail(2.0):.5f}"


def test_importance_sampling_stderr_is_honest():
    # The spread of independent IS estimates should match the reported standard error.
    ests, ses = [], []
    for seed in range(40):
        e, s = m.tail_prob_is(4.0, 2_000, np.random.default_rng(100 + seed))
        ests.append(e)
        ses.append(s)
    ratio = np.std(ests, ddof=1) / np.mean(ses)
    assert 0.6 < ratio < 1.5, f"std of estimates / mean reported stderr = {ratio:.2f}, expected about 1"


def gaussian_log_target(x):  # N(3, 0.5^2) up to a huge additive constant
    return -((x - 3.0) ** 2) / (2 * 0.25) + 1000.0


def wide_proposal(n, rng):
    return 3.0 * rng.standard_normal(n)


def wide_log_proposal(x):
    return -(x**2) / 18.0 - math.log(3.0 * math.sqrt(2 * math.pi))


def test_self_normalized_is_moments():
    n = 100_000
    mean, ess = m.self_normalized_is(lambda x: x, gaussian_log_target, wide_proposal, wide_log_proposal, n,
                                     np.random.default_rng(6))
    assert np.isfinite(mean), f"estimate is {mean}: subtract the max log-weight before exp"
    assert abs(mean - 3.0) < 0.03, f"E[X] = {mean:.4f}, expected 3.0"
    assert 1.0 <= ess <= n, f"ESS {ess} must lie in [1, n]"
    assert 0.05 * n < ess < 0.5 * n, f"ESS {ess:.0f} looks wrong for this proposal (expected roughly 0.14 n)"
    second, _ = m.self_normalized_is(lambda x: x**2, gaussian_log_target, wide_proposal, wide_log_proposal, n,
                                     np.random.default_rng(7))
    assert abs(second - 9.25) < 0.1, f"E[X^2] = {second:.4f}, expected 9.25"


def test_self_normalized_is_with_proposal_equal_to_target():
    rng_a, rng_b = np.random.default_rng(8), np.random.default_rng(8)
    est, ess = m.self_normalized_is(np.cos, wide_log_proposal, wide_proposal, wide_log_proposal, 1000, rng_a)
    x = wide_proposal(1000, rng_b)
    assert abs(ess - 1000) < 1e-6, f"equal weights must give ESS = n = 1000, got {ess}"
    assert abs(est - np.cos(x).mean()) < 1e-12, "equal weights must give the plain average"
