import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def random_rotation(d, rng):
    q, r = np.linalg.qr(rng.normal(size=(d, d)))
    return q * np.sign(np.diag(r))


def features(n, stds, rng):
    """Gaussian features with the given per-component standard deviations, randomly rotated, offset."""
    d = len(stds)
    return (rng.normal(size=(n, d)) * stds) @ random_rotation(d, rng).T + rng.normal(size=d)


def brute_force(X, X_q):
    """eigh of the covariance (a different algorithm from the SVD) and one loop per component."""
    Xc = X - X.mean(0)
    evals, evecs = np.linalg.eigh(Xc.T @ Xc / len(X))
    order = np.argsort(evals)[::-1]
    E = X_q - X
    sig, noi = [], []
    for k in order:
        v = evecs[:, k]
        sig.append(np.mean([(x @ v) ** 2 for x in Xc]))
        noi.append(np.mean([(e @ v) ** 2 for e in E]))
    sig, noi = np.array(sig), np.array(noi)
    return sig, noi, 10 * np.log10(sig / noi), np.cumsum(sig) / sig.sum()


def test_docstring_example():
    rng = np.random.default_rng(0)
    X = features(20000, np.array([2.0, 1.0]), rng)
    X_q = X + 0.1 * rng.normal(size=X.shape)
    out = m.spectral_sqnr(X, X_q)
    np.testing.assert_allclose(out.signal_var, [4.0, 1.0], rtol=0.05)
    np.testing.assert_allclose(out.noise_var, [0.01, 0.01], rtol=0.05)
    np.testing.assert_allclose(out.sqnr_db, [26.0, 20.0], atol=0.3)
    np.testing.assert_allclose(out.cum_explained, [0.8, 1.0], atol=0.01)
    assert m.noise_bandwidth(np.array([30.0, 20.0, 5.0, -1.0, 3.0])) == 3
    assert m.noise_bandwidth(np.array([30.0, 20.0, 5.0, -1.0, 3.0]), 10.0) == 2


def test_matches_brute_force_projection_loop():
    rng = np.random.default_rng(1)
    X = features(300, 2.0 ** -np.arange(6), rng)
    X_q = X + 0.05 * rng.normal(size=X.shape) + 0.02  # noise with a small systematic bias
    out = m.spectral_sqnr(X, X_q)
    assert all(a.shape == (6,) for a in out), "all four arrays have shape (D,)"
    for got, want, name in zip(out, brute_force(X, X_q), m.SpectralNoise._fields):
        np.testing.assert_allclose(got, want, rtol=1e-8, err_msg=f"{name} (noise is NOT centered; divide by N)")


def test_decaying_spectrum_with_rounding_noise():
    rng = np.random.default_rng(2)
    X = features(5000, 2.0 ** (-np.arange(16) / 2), rng)  # variance halves at every component
    step = 0.02
    X_q = step * np.round(X / step)  # uniform quantizer: ~white noise of variance step^2 / 12
    out = m.spectral_sqnr(X, X_q)
    assert np.all(np.diff(out.sqnr_db) < 0), f"SQNR must decrease with the component index: {out.sqnr_db.round(1)}"
    np.testing.assert_allclose(out.noise_var, step**2 / 12, rtol=0.1, err_msg="rounding noise is roughly isotropic")
    assert out.sqnr_db[0] - out.sqnr_db[-1] > 40, "the spread of SQNR mirrors the spread of the spectrum"
    bw = m.noise_bandwidth(out.sqnr_db, threshold_db=10.0)
    assert 0 < bw < 16 and out.sqnr_db[bw] < 10.0 <= out.sqnr_db[bw - 1]


def test_exactly_isotropic_noise_is_flat():
    rng = np.random.default_rng(3)
    N, D, sigma = 2000, 8, 0.03
    X = features(N, np.linspace(3.0, 0.1, D), rng)
    Q, _ = np.linalg.qr(rng.normal(size=(N, D)))  # orthonormal columns: E^T E = sigma^2 N I exactly
    X_q = X + sigma * np.sqrt(N) * Q
    out = m.spectral_sqnr(X, X_q)
    np.testing.assert_allclose(out.noise_var, sigma**2, rtol=1e-10, err_msg="isotropic noise: same power on every direction")
    np.testing.assert_allclose(out.sqnr_db, 10 * np.log10(out.signal_var / sigma**2), rtol=1e-10)


def test_isotropic_signal_gives_flat_sqnr():
    # A (nearly) flat spectrum and white noise: about the same SQNR in every direction.
    rng = np.random.default_rng(4)
    X = features(5000, np.ones(16), rng)
    X_q = X + 0.05 * rng.normal(size=X.shape)
    out = m.spectral_sqnr(X, X_q)
    assert np.ptp(out.sqnr_db) < 1.5, f"isotropic signal and noise: SQNR should be flat, spread {np.ptp(out.sqnr_db):.2f} dB"


def test_invariances_and_bookkeeping():
    rng = np.random.default_rng(5)
    X = features(1000, np.array([3.0, 1.0, 0.5, 0.2]), rng)
    X_q = X + 0.01 * rng.normal(size=X.shape)
    base = m.spectral_sqnr(X, X_q)
    np.testing.assert_allclose(base.signal_var.sum(), X.var(axis=0).sum(), rtol=1e-10)
    assert np.all(np.diff(base.signal_var) <= 0), "components ordered by decreasing variance"
    assert np.all(np.diff(base.cum_explained) >= 0) and base.cum_explained[-1] == pytest.approx(1.0)
    shifted = m.spectral_sqnr(X + 7.0, X_q + 7.0)  # same noise, translated features: centering
    np.testing.assert_allclose(shifted.sqnr_db, base.sqnr_db, rtol=1e-8)
    R = random_rotation(4, rng)
    rotated = m.spectral_sqnr(X @ R, X_q @ R)  # PCA is rotation-equivariant
    np.testing.assert_allclose(rotated.sqnr_db, base.sqnr_db, rtol=1e-8)
    scaled = m.spectral_sqnr(10 * X, 10 * X_q)
    np.testing.assert_allclose(scaled.sqnr_db, base.sqnr_db, rtol=1e-8)
    np.testing.assert_allclose(scaled.noise_var, 100 * base.noise_var, rtol=1e-8)


def test_noise_bandwidth_edges():
    assert m.noise_bandwidth(np.array([12.0, 8.0, 3.0])) == 3, "no component below 0 dB: all survive"
    assert m.noise_bandwidth(np.array([-2.0, 8.0, 3.0])) == 0
    assert m.noise_bandwidth(np.array([12.0, 8.0, 3.0]), threshold_db=8.0) == 2
    assert isinstance(m.noise_bandwidth(np.array([1.0])), int)
