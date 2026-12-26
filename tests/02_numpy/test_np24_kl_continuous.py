import math

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

LOG_2PI = math.log(2 * math.pi)


# ---------------------------------------------------------------- reference densities (test side)
def normal(mu, s):
    return lambda x: -0.5 * ((np.asarray(x) - mu) / s) ** 2 - math.log(s) - 0.5 * LOG_2PI


def laplace(mu, b):
    return lambda x: -np.abs(np.asarray(x) - mu) / b - math.log(2 * b)


def uniform(a, b):
    return lambda x: np.where((np.asarray(x) >= a) & (np.asarray(x) <= b), -math.log(b - a), -np.inf)


def cauchy(x):
    return -np.log(np.pi * (1 + np.asarray(x) ** 2))


def mixture(weights, mus, sds):
    comps = [normal(mu, s) for mu, s in zip(mus, sds)]

    def log_density(x):
        stacked = np.stack([math.log(w) + c(x) for w, c in zip(weights, comps)])
        top = stacked.max(axis=0)
        return top + np.log(np.exp(stacked - top).sum(axis=0))

    return log_density


def sample_mixture(weights, mus, sds):
    def sample(n, rng):
        k = rng.choice(len(weights), size=n, p=weights)
        return np.asarray(mus)[k] + np.asarray(sds)[k] * rng.standard_normal(n)

    return sample


def ref_gaussian_kl(mu0, s0, mu1, s1):
    """0.5 * (var ratio + scaled mean gap - 1 + log var ratio), written in variances."""
    v0, v1 = s0**2, s1**2
    return 0.5 * (v0 / v1 + (mu1 - mu0) ** 2 / v1 - 1.0 + math.log(v1 / v0))


def ref_kl_normal_laplace(mu, s, m0, b):
    """KL(N(mu, s^2) || Laplace(m0, b)) = -H(normal) + log(2b) + E|X - m0| / b (folded-normal mean)."""
    d = mu - m0
    e_abs = s * math.sqrt(2 / math.pi) * math.exp(-(d**2) / (2 * s**2)) + d * math.erf(d / (s * math.sqrt(2)))
    return -0.5 * (1 + LOG_2PI + 2 * math.log(s)) + math.log(2 * b) + e_abs / b


def ref_kl_laplace_normal(m0, b, mu, s):
    """KL(Laplace(m0, b) || N(mu, s^2)) = -H(laplace) + 0.5 log(2 pi s^2) + E(X - mu)^2 / (2 s^2)."""
    return -(1 + math.log(2 * b)) + 0.5 * LOG_2PI + math.log(s) + (2 * b**2 + (m0 - mu) ** 2) / (2 * s**2)


# ---------------------------------------------------------------- gaussian_kl
def test_gaussian_kl_docstring_examples():
    got = m.gaussian_kl(0.0, 1.0, 0.0, 2.0)
    np.testing.assert_allclose(got, math.log(2) + 1 / 8 - 1 / 2, rtol=1e-12, err_msg="gaussian_kl(0, 1, 0, 2)")
    got = m.gaussian_kl(0.0, 2.0, 0.0, 1.0)
    np.testing.assert_allclose(got, -math.log(2) + 2 - 1 / 2, rtol=1e-12, err_msg="gaussian_kl(0, 2, 0, 1)")
    got = m.gaussian_kl(0.0, 1.0, 1.0, 1.0)
    np.testing.assert_allclose(got, 0.5, rtol=1e-12, err_msg="gaussian_kl(0, 1, 1, 1): unit variances, mean gap 1")


def test_gaussian_kl_random_parameters_and_identity():
    rng = np.random.default_rng(0)
    for _ in range(20):
        mu0, mu1 = rng.normal(scale=3, size=2)
        s0, s1 = rng.uniform(0.2, 4.0, size=2)
        got = m.gaussian_kl(mu0, s0, mu1, s1)
        want = ref_gaussian_kl(mu0, s0, mu1, s1)
        assert isinstance(got, float), f"gaussian_kl must return a float, got {type(got)}"
        np.testing.assert_allclose(
            got, want, rtol=1e-10, err_msg=f"gaussian_kl({mu0:.3f}, {s0:.3f}, {mu1:.3f}, {s1:.3f}) (s are standard deviations)"
        )
        assert abs(m.gaussian_kl(mu0, s0, mu0, s0)) < 1e-12, "KL(p || p) must be 0"


# ---------------------------------------------------------------- kl_quadrature
def test_quadrature_docstring_examples():
    got = m.kl_quadrature(normal(0, 1), normal(1, 2), -12, 12, 2001)
    np.testing.assert_allclose(got, ref_gaussian_kl(0, 1, 1, 2), rtol=1e-8, err_msg="KL(N(0,1) || N(1,2^2))")
    got = m.kl_quadrature(uniform(0, 1), uniform(-1, 2), -3, 3, 6001)
    np.testing.assert_allclose(got, 1.0997109009567776, rtol=1e-9, err_msg="KL(U(0,1) || U(-1,2)) docstring example")


def test_quadrature_is_the_trapezoid_rule_on_linspace():
    # A deliberately coarse grid, so that any other rule (or a grid without both endpoints) differs.
    lp, lq = normal(0.3, 1.0), normal(-0.5, 1.4)
    for lo, hi, n in [(-2.0, 3.0, 7), (-1.0, 1.5, 2), (-4.0, 4.0, 12)]:
        x = np.linspace(lo, hi, n)
        want = np.trapezoid(np.exp(lp(x)) * (lp(x) - lq(x)), x)
        got = m.kl_quadrature(lp, lq, lo, hi, n)
        np.testing.assert_allclose(
            got, want, rtol=1e-12, err_msg=f"lo={lo}, hi={hi}, n={n}: expected the trapezoid rule on np.linspace(lo, hi, n)"
        )


def test_quadrature_gaussians_both_directions_against_closed_form():
    pairs = [(0.0, 1.0, 1.0, 2.0), (0.0, 1.0, 0.0, 3.0), (-1.0, 0.5, 2.0, 1.5), (2.0, 2.5, 0.0, 0.7)]
    for mu0, s0, mu1, s1 in pairs:
        p, q = normal(mu0, s0), normal(mu1, s1)
        forward = m.kl_quadrature(p, q, -40, 40, 16001)
        reverse = m.kl_quadrature(q, p, -40, 40, 16001)
        np.testing.assert_allclose(
            forward, ref_gaussian_kl(mu0, s0, mu1, s1), rtol=1e-6, err_msg=f"KL(N({mu0},{s0}^2) || N({mu1},{s1}^2))"
        )
        np.testing.assert_allclose(
            reverse, ref_gaussian_kl(mu1, s1, mu0, s0), rtol=1e-6, err_msg=f"KL(N({mu1},{s1}^2) || N({mu0},{s0}^2))"
        )
        assert abs(forward - reverse) > 0.05, f"KL is not symmetric, but got {forward:.4f} both ways for {(mu0, s0, mu1, s1)}"


def test_quadrature_stays_in_log_space():
    # q(x) = exp(-1250)-ish on the whole grid: 0.0 in float64. log q is fine; p / q is not.
    got = m.kl_quadrature(normal(0, 1), normal(50, 1), -12, 12, 4001)
    assert math.isfinite(got), f"got {got}: q underflows to 0, so compute lp - lq from the log-densities, not log(p / q)"
    np.testing.assert_allclose(got, 1250.0, rtol=1e-8, err_msg="KL(N(0,1) || N(50,1)) = 50^2 / 2")
    got = m.kl_quadrature(normal(50, 1), normal(0, 1), 38, 62, 4001)
    np.testing.assert_allclose(got, 1250.0, rtol=1e-8, err_msg="KL(N(50,1) || N(0,1)) = 50^2 / 2")


def test_quadrature_zero_density_regions():
    dx = 6 / 6000
    got = m.kl_quadrature(uniform(0, 1), uniform(-1, 2), -3, 3, 6001)
    assert not math.isnan(got), "nan: where p = q = 0 the integrand is 0 log 0 = 0; mask p > 0 before subtracting"
    assert abs(got - math.log(3)) < 2 * dx * math.log(3), f"KL(U(0,1) || U(-1,2)) = {got}, expected about log 3"
    got = m.kl_quadrature(uniform(0, 1), normal(0, 1), -5, 5, 10001)
    want = 0.5 * LOG_2PI + 1 / 6  # -H(U) = 0, -E[log N(x)] = 0.5 log(2 pi) + E[x^2] / 2
    assert not math.isnan(got), "nan: where p = 0 < q the integrand is 0 * (-inf) = nan unless you mask p > 0"
    assert abs(got - want) < 0.005, f"KL(U(0,1) || N(0,1)) = {got}, expected about {want:.4f}"


def test_quadrature_infinite_when_q_vanishes_where_p_does_not():
    got = m.kl_quadrature(uniform(-1, 2), uniform(0, 1), -3, 3, 6001)
    assert got == math.inf, f"KL(U(-1,2) || U(0,1)) must be inf (q = 0 on [-1, 0) where p > 0), got {got}"
    got = m.kl_quadrature(normal(0, 1), uniform(-5, 5), -8, 8, 1601)
    assert got == math.inf, f"KL(N(0,1) || U(-5,5)) must be inf (the Gaussian has mass beyond 5), got {got}"
    got = m.kl_quadrature(uniform(-5, 5), normal(0, 1), -8, 8, 1601)
    assert math.isfinite(got), f"KL(U(-5,5) || N(0,1)) is finite (q > 0 everywhere), got {got}"


def test_quadrature_gaussian_vs_laplace():
    cases = [(0.0, 1.0, 0.0, 1.0), (0.5, 1.5, -0.3, 2.0), (-1.0, 0.7, 1.0, 0.5)]
    for mu, s, m0, b in cases:
        got = m.kl_quadrature(normal(mu, s), laplace(m0, b), -40, 40, 40001)
        want = ref_kl_normal_laplace(mu, s, m0, b)
        np.testing.assert_allclose(got, want, rtol=1e-5, err_msg=f"KL(N({mu},{s}^2) || Laplace({m0},{b}))")
        got = m.kl_quadrature(laplace(m0, b), normal(mu, s), -60, 60, 60001)
        want = ref_kl_laplace_normal(m0, b, mu, s)
        np.testing.assert_allclose(got, want, rtol=1e-5, err_msg=f"KL(Laplace({m0},{b}) || N({mu},{s}^2))")
    forward = m.kl_quadrature(normal(0, 1), laplace(0, 1), -40, 40, 40001)
    reverse = m.kl_quadrature(laplace(0, 1), normal(0, 1), -40, 40, 40001)
    assert reverse > 3 * forward, f"KL(N || Laplace) = {forward:.4f} should be much smaller than KL(Laplace || N) = {reverse:.4f}"


def test_quadrature_non_negative_and_zero_for_identical_densities():
    rng = np.random.default_rng(1)
    for trial in range(12):
        w = rng.dirichlet([2.0, 2.0])
        p = mixture(w, rng.normal(scale=2, size=2), rng.uniform(0.4, 1.5, size=2))
        q = normal(rng.normal(), rng.uniform(0.8, 2.5)) if trial % 2 else laplace(rng.normal(), rng.uniform(0.8, 2.0))
        kl_pq = m.kl_quadrature(p, q, -30, 30, 6001)
        kl_qp = m.kl_quadrature(q, p, -30, 30, 6001)
        assert kl_pq > -1e-9 and kl_qp > -1e-9, f"trial {trial}: KL must be >= 0, got {kl_pq:.6f} and {kl_qp:.6f}"
        assert abs(kl_pq - kl_qp) > 1e-4, f"trial {trial}: KL(p||q) and KL(q||p) should differ, both {kl_pq:.6f}"
        assert abs(m.kl_quadrature(p, p, -30, 30, 6001)) < 1e-12, f"trial {trial}: KL(p || p) must be 0"


def test_heavy_tailed_p_light_tailed_q_grows_with_the_window():
    # KL(Cauchy || N(0,1)) = +inf because E_Cauchy[x^2] = inf. On [-L, L] the integral is about L / pi:
    # finite for every window, but it never converges.
    values = []
    for L in (1e2, 1e3, 1e4):
        n = int(20 * L) + 1  # dx = 0.1
        got = m.kl_quadrature(cauchy, normal(0, 1), -L, L, n)
        x = np.linspace(-L, L, n)
        want = np.trapezoid(np.exp(cauchy(x)) * (cauchy(x) - normal(0, 1)(x)), x)
        assert math.isfinite(got), f"L={L}: the truncated integral is finite (log N(x) = -x^2/2 is fine in log space), got {got}"
        np.testing.assert_allclose(got, want, rtol=1e-8, err_msg=f"KL(Cauchy || N(0,1)) on [-{L}, {L}]")
        values.append(got)
    assert values[2] > 1000 and values[2] > 8 * values[1] > 64 * values[0], (
        f"window values {values}: they should grow roughly like L / pi (a symptom of infinite KL)"
    )
    # The reverse direction has a finite KL: the value converges as the window widens.
    a = m.kl_quadrature(normal(0, 1), cauchy, -20, 20, 4001)
    b = m.kl_quadrature(normal(0, 1), cauchy, -80, 80, 16001)
    assert abs(a - b) < 1e-8 and 0 < a < 1, f"KL(N(0,1) || Cauchy) should converge to a small value, got {a} and {b}"


# ---------------------------------------------------------------- kl_monte_carlo
def test_monte_carlo_formula_on_fixed_samples():
    values = np.array([-1.0, 0.25, 0.5, 2.0, 3.5])
    lp, lq = normal(0, 1), normal(1, 2)
    est, se = m.kl_monte_carlo(lambda n, rng: values[:n], lp, lq, 5, np.random.default_rng(0))
    r = lp(values) - lq(values)
    assert isinstance(est, float) and isinstance(se, float), f"return two floats, got {type(est)}, {type(se)}"
    np.testing.assert_allclose(est, r.mean(), rtol=1e-12, err_msg="estimate = mean of log_p(x) - log_q(x)")
    np.testing.assert_allclose(
        se, r.std(ddof=1) / math.sqrt(5), rtol=1e-12, err_msg="stderr = std(log-ratio, ddof=1) / sqrt(n)"
    )


def test_monte_carlo_calls_the_sampler_once_with_rng():
    calls = []

    def sampler(n, rng):
        calls.append(n)
        return rng.standard_normal(n)

    a = m.kl_monte_carlo(sampler, normal(0, 1), normal(1, 2), 1000, np.random.default_rng(7))
    assert calls == [1000], f"sample_p should be called once as sample_p(n, rng); calls with n = {calls}"
    b = m.kl_monte_carlo(sampler, normal(0, 1), normal(1, 2), 1000, np.random.default_rng(7))
    assert a == b, "same seed, same answer: draw the samples with the rng you are given"


def test_monte_carlo_gaussians_against_closed_form():
    n = 100_000
    # p = N(0, 1), q = N(1, 2^2): r = log 2 + 1/8 - x/4 - 3 x^2 / 8, Var r = 1/16 + (3/8)^2 * 2 = 0.34375
    est, se = m.kl_monte_carlo(lambda k, r: r.standard_normal(k), normal(0, 1), normal(1, 2), n, np.random.default_rng(0))
    exact = ref_gaussian_kl(0, 1, 1, 2)
    want_se = math.sqrt(0.34375 / n)
    assert abs(se - want_se) < 0.05 * want_se, f"stderr {se:.5f}, expected about sd(log-ratio) / sqrt(n) = {want_se:.5f}"
    assert abs(est - exact) < 4 * se, f"KL(N(0,1) || N(1,2^2)) estimate {est:.4f} +- {se:.4f}, exact {exact:.4f}"
    # The other direction: sample from N(1, 2^2) instead.
    est2, se2 = m.kl_monte_carlo(
        lambda k, r: 1 + 2 * r.standard_normal(k), normal(1, 2), normal(0, 1), n, np.random.default_rng(1)
    )
    exact2 = ref_gaussian_kl(1, 2, 0, 1)
    assert abs(est2 - exact2) < 4 * se2, f"KL(N(1,2^2) || N(0,1)) estimate {est2:.4f} +- {se2:.4f}, exact {exact2:.4f}"


def test_monte_carlo_stays_in_log_space():
    # r = log p - log q = 1250 - 50 x exactly, so the stderr is 50 / sqrt(n).
    n = 10_000
    est, se = m.kl_monte_carlo(lambda k, r: r.standard_normal(k), normal(0, 1), normal(50, 1), n, np.random.default_rng(2))
    assert math.isfinite(est), f"got {est}: q(x) underflows to 0, use log_p(x) - log_q(x) directly"
    assert abs(se - 50 / math.sqrt(n)) < 0.05 * 50 / math.sqrt(n), f"stderr {se:.4f}, expected about {50 / math.sqrt(n):.4f}"
    assert abs(est - 1250.0) < 4 * se, f"KL(N(0,1) || N(50,1)) estimate {est:.3f} +- {se:.3f}, exact 1250"


def test_monte_carlo_agrees_with_quadrature_on_a_mixture():
    weights, mus, sds = [0.3, 0.7], [-2.0, 1.5], [0.5, 1.0]
    p, q = mixture(weights, mus, sds), laplace(0.0, 1.5)
    quad = m.kl_quadrature(p, q, -30, 30, 12001)
    est, se = m.kl_monte_carlo(sample_mixture(weights, mus, sds), p, q, 100_000, np.random.default_rng(3))
    assert abs(est - quad) < 4 * se, f"Monte Carlo {est:.4f} +- {se:.4f} vs quadrature {quad:.4f} for a Gaussian mixture"
    assert 0 < se < 0.01, f"stderr {se} is implausible for n = 100000"
