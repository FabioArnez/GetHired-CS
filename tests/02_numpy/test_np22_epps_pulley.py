import math

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference_statistic(x, t_max, n_points):
    """Independent reference: complex ECF, np.trapezoid on [0, t_max], doubled by symmetry."""
    t = np.linspace(0.0, t_max, n_points)
    phi = np.exp(-(t**2) / 2)
    psi = np.exp(1j * np.outer(x, t)).mean(axis=0)
    return 2 * len(x) * np.trapezoid(np.abs(psi - phi) ** 2 * phi, t)


def fine_grid_integral(x, t_max=3.0, n_points=20_001):
    """Brute force: the integral over the full interval [-t_max, t_max] on a very fine grid."""
    t = np.linspace(-t_max, t_max, n_points)
    phi = np.exp(-(t**2) / 2)
    psi = np.exp(1j * np.outer(x, t)).mean(axis=0)
    return len(x) * np.trapezoid(np.abs(psi - phi) ** 2 * phi, t)


def test_ecf_docstring_example_and_complex_reference():
    re, im = m.ecf(np.zeros(3), np.array([0.0, 1.0]))
    np.testing.assert_allclose(re, [1.0, 1.0])
    np.testing.assert_allclose(im, [0.0, 0.0])
    rng = np.random.default_rng(0)
    x, t = rng.normal(size=50), np.linspace(-2, 4, 7)
    re, im = m.ecf(x, t)
    assert re.shape == (7,) and im.shape == (7,), f"ecf must return two (K,) arrays, got {re.shape}, {im.shape}"
    want = np.exp(1j * np.outer(x, t)).mean(axis=0)
    np.testing.assert_allclose(re, want.real, rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(im, want.imag, rtol=1e-12, atol=1e-14)
    re2, im2 = m.ecf(-x, t)
    np.testing.assert_allclose(re2, re, atol=1e-14, err_msg="ecf(-x) is the complex conjugate of ecf(x)")
    np.testing.assert_allclose(im2, -im, atol=1e-14, err_msg="ecf(-x) is the complex conjugate of ecf(x)")


def test_ecf_of_many_columns():
    rng = np.random.default_rng(1)
    X, t = rng.normal(size=(40, 5)), np.linspace(0, 3, 17)
    re, im = m.ecf(X, t)
    assert re.shape == (5, 17) and im.shape == (5, 17), f"ecf of (N, M) samples must give (M, K) arrays, got {re.shape}"
    for j in range(5):
        r, i = m.ecf(X[:, j], t)
        np.testing.assert_allclose(re[j], r, rtol=1e-12, atol=1e-14, err_msg=f"column {j}")
        np.testing.assert_allclose(im[j], i, rtol=1e-12, atol=1e-14, err_msg=f"column {j}")


def test_ecf_of_standard_normal_approaches_its_cf():
    x = np.random.default_rng(2).standard_normal(100_000)
    t = np.linspace(0, 3, 13)
    re, im = m.ecf(x, t)
    np.testing.assert_allclose(re, np.exp(-(t**2) / 2), atol=0.01)
    np.testing.assert_allclose(im, 0.0, atol=0.01)


def test_quadrature_nodes_and_weights():
    t, w = m.quadrature(3.0, 3)
    np.testing.assert_allclose(t, [0.0, 1.5, 3.0])
    np.testing.assert_allclose(w, [1.5, 3.0 * math.exp(-1.125), 1.5 * math.exp(-4.5)], rtol=1e-12,
                               err_msg="weights: 2 dt inside, dt at the endpoints, times exp(-t^2/2)")
    t, w = m.quadrature()
    assert t.shape == (17,) and w.shape == (17,), "defaults are t_max = 3.0 and n_points = 17"
    ts = np.linspace(0, 3, 17)
    np.testing.assert_allclose(t, ts)
    # For even g, sum g(t_k) w_k approximates the integral of g(t) exp(-t^2/2) over [-3, 3].
    np.testing.assert_allclose(w.sum(), 2 * np.trapezoid(np.exp(-(ts**2) / 2), ts), rtol=1e-12)
    assert abs(w.sum() - math.sqrt(2 * math.pi) * math.erf(3 / math.sqrt(2))) < 0.01


def test_statistic_matches_reference_recipe():
    rng = np.random.default_rng(3)
    for x in (rng.standard_normal(200), rng.uniform(-2, 2, 150), 0.3 + 2 * rng.standard_normal(80)):
        for t_max, n_points in ((3.0, 17), (5.0, 9), (2.0, 33)):
            got = m.epps_pulley(x, t_max=t_max, n_points=n_points)
            want = reference_statistic(x, t_max, n_points)
            assert isinstance(got, float), f"epps_pulley must return a float, got {type(got)}"
            assert abs(got - want) < 1e-10 * max(1.0, want), (
                f"N={len(x)}, t_max={t_max}, n_points={n_points}: got {got:.6f}, expected {want:.6f}"
            )


def test_statistic_matches_fine_grid_integral():
    rng = np.random.default_rng(4)
    cases = {
        "normal": rng.standard_normal(500),
        "collapsed": np.zeros(500),
        "uniform": rng.uniform(-math.sqrt(3), math.sqrt(3), 500),
        "std 3": 3 * rng.standard_normal(500),
    }
    for name, x in cases.items():
        want = fine_grid_integral(x)
        got17 = m.epps_pulley(x)
        assert abs(got17 - want) < 0.01 * want, f"{name}: 17 knots give {got17:.4f}, fine-grid integral {want:.4f}"
        got_fine = m.epps_pulley(x, t_max=3.0, n_points=2001)
        assert abs(got_fine - want) < 1e-5 * want, f"{name}: 2001 knots give {got_fine:.6f}, fine grid {want:.6f}"


def test_statistic_is_small_for_gaussian_samples():
    got = m.epps_pulley(np.random.default_rng(5).standard_normal(1000))
    assert 0 <= got < 5, f"standard normal samples gave {got:.3f}; expected about 1"
    # The N-scaled statistic has mean ~1.05 under the null, whatever N is.
    vals = [m.epps_pulley(np.random.default_rng(100 + s).standard_normal(200)) for s in range(100)]
    assert 0.75 < np.mean(vals) < 1.4, f"mean statistic over 100 Gaussian batches is {np.mean(vals):.3f}, expected ~1.05"


def test_statistic_is_large_for_non_gaussian_samples():
    rng = np.random.default_rng(6)
    n = 1000
    cases = {
        "collapsed (all equal)": np.full(n, 0.7),
        "uniform with unit variance": rng.uniform(-math.sqrt(3), math.sqrt(3), n),
        "std 3": 3 * rng.standard_normal(n),
        "std 0.3": 0.3 * rng.standard_normal(n),
        "mean 1": 1 + rng.standard_normal(n),
    }
    for name, x in cases.items():
        got = m.epps_pulley(x)
        assert got > 8, f"{name}: statistic {got:.2f}, expected far above the Gaussian level (~1)"
    u = rng.uniform(-math.sqrt(3), math.sqrt(3), 4 * n)
    ratio = m.epps_pulley(u) / m.epps_pulley(u[:n])
    assert 2.5 < ratio < 5.5, f"for a fixed non-Gaussian law the statistic grows ~linearly in N; 4x N gave x{ratio:.2f}"


def test_sliced_is_small_for_isotropic_gaussian():
    z = np.random.default_rng(7).standard_normal((500, 16))
    got = m.sliced_epps_pulley(z, 64, np.random.default_rng(0))
    assert isinstance(got, float), f"sliced_epps_pulley must return a float, got {type(got)}"
    assert got < 3, f"isotropic Gaussian data gave {got:.3f}; expected about 1"


def test_sliced_is_large_for_low_rank_or_anisotropic_data():
    rng = np.random.default_rng(8)
    N, D = 500, 16
    Q, _ = np.linalg.qr(rng.standard_normal((D, 2)))
    low_rank = rng.standard_normal((N, 2)) @ Q.T * math.sqrt(D / 2)  # rank 2, same total variance as N(0, I)
    got = m.sliced_epps_pulley(low_rank, 64, np.random.default_rng(1))
    assert got > 20, f"rank-2 (dimensionally collapsed) data gave {got:.2f}; expected a large statistic"
    aniso = rng.standard_normal((N, D))
    aniso[:, 0] *= 5.0
    iso = m.sliced_epps_pulley(rng.standard_normal((N, D)), 64, np.random.default_rng(2))
    got = m.sliced_epps_pulley(aniso, 64, np.random.default_rng(2))
    assert got > iso + 5, f"one stretched axis: {got:.2f}, isotropic: {iso:.2f}"


def test_sliced_in_one_dimension_equals_the_1d_statistic():
    # D = 1: every unit direction is +1 or -1, and the statistic is symmetric under x -> -x.
    x = np.random.default_rng(9).uniform(-2, 2, size=300)
    want = m.epps_pulley(x)
    got = m.sliced_epps_pulley(x[:, None], 8, np.random.default_rng(3))
    assert abs(got - want) < 1e-9 * want, f"D = 1: sliced {got:.6f} vs 1-D {want:.6f} (normalize the directions)"


def test_sliced_uses_the_given_rng():
    z = np.random.default_rng(10).standard_normal((100, 5)) * np.array([1.0, 2.0, 0.5, 1.0, 1.0])
    a = m.sliced_epps_pulley(z, 16, np.random.default_rng(4))
    b = m.sliced_epps_pulley(z, 16, np.random.default_rng(4))
    assert a == b, "the same rng seed must give the same directions and the same statistic"
