import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def random_spd(rng, n, scale=1.0):
    A = rng.normal(size=(n, n))
    return scale * (A @ A.T + n * np.eye(n))


def test_constant_velocity_model():
    F, H, Q, R = m.constant_velocity_model(dt=0.5, q=2.0, r=3.0)
    np.testing.assert_allclose(F, [[1, 0, 0.5, 0], [0, 1, 0, 0.5], [0, 0, 1, 0], [0, 0, 0, 1]])
    np.testing.assert_allclose(H, [[1, 0, 0, 0], [0, 1, 0, 0]])
    G = np.array([0.5**2 / 2, 0.5])  # acceleration -> (position, velocity) over one step
    Q1 = 2.0 * np.outer(G, G)
    want_Q = np.zeros((4, 4))
    for axis in (0, 1):  # x-block uses indices (0, 2), y-block (1, 3)
        idx = np.ix_([axis, axis + 2], [axis, axis + 2])
        want_Q[idx] = Q1
    np.testing.assert_allclose(Q, want_Q, err_msg="Q = q * [[dt^4/4 I, dt^3/2 I], [dt^3/2 I, dt^2 I]]")
    np.testing.assert_allclose(R, 3.0 * np.eye(2))


def test_predict_matches_formula():
    rng = np.random.default_rng(0)
    F, Q, P0 = rng.normal(size=(3, 3)), random_spd(rng, 3), random_spd(rng, 3)
    H, R, x0 = rng.normal(size=(2, 3)), random_spd(rng, 2), rng.normal(size=3)
    kf = m.KalmanFilter(F, H, Q, R, x0, P0)
    assert kf.K is None, "K should be None before the first update"
    x = kf.predict()
    np.testing.assert_allclose(x, F @ x0)
    np.testing.assert_allclose(kf.x, F @ x0)
    np.testing.assert_allclose(kf.P, F @ P0 @ F.T + Q, rtol=1e-12)


def test_update_matches_textbook_formula():
    rng = np.random.default_rng(1)
    F, Q, P0 = np.eye(3), random_spd(rng, 3), random_spd(rng, 3)
    H, R, x0, z = rng.normal(size=(2, 3)), random_spd(rng, 2), rng.normal(size=3), rng.normal(size=2)
    kf = m.KalmanFilter(F, H, Q, R, x0, P0)
    x = kf.update(z)
    S = H @ P0 @ H.T + R
    K = P0 @ H.T @ np.linalg.inv(S)
    np.testing.assert_allclose(kf.K, K, rtol=1e-9, err_msg="K = P H^T S^-1")
    np.testing.assert_allclose(x, x0 + K @ (z - H @ x0), rtol=1e-9)
    np.testing.assert_allclose(kf.P, (np.eye(3) - K @ H) @ P0, rtol=1e-9, atol=1e-9,
                               err_msg="posterior covariance (Joseph form equals (I - K H) P for the optimal K)")


def test_inputs_are_copied():
    x0, P0 = np.zeros(2), np.eye(2)
    kf = m.KalmanFilter(np.eye(2), np.eye(2), np.eye(2), np.eye(2), x0, P0)
    kf.predict()
    kf.update(np.ones(2))
    assert np.all(x0 == 0) and np.all(P0 == np.eye(2)), "the caller's x0 / P0 were modified: copy them"


def test_tracking_beats_raw_measurements_and_keeps_P_valid():
    rng = np.random.default_rng(2)
    dt, q, r = 0.1, 0.5, 1.0
    states, meas = m.simulate_cv_track(400, dt, q, r, rng)
    F, H, Q, R = m.constant_velocity_model(dt, q, r)
    kf = m.KalmanFilter(F, H, Q, R, x0=np.array([meas[0, 0], meas[0, 1], 0.0, 0.0]), P0=np.diag([r, r, 10.0, 10.0]))
    est = np.empty((400, 4))
    for t in range(400):
        kf.predict()
        est[t] = kf.update(meas[t])
        P = kf.P
        assert np.allclose(P, P.T, atol=1e-9), f"step {t}: P is not symmetric"
        assert np.linalg.eigvalsh(P).min() > -1e-9, f"step {t}: P is not positive semi-definite"
    rmse_meas = np.sqrt(np.mean((meas[50:] - states[50:, :2]) ** 2))
    rmse_kf = np.sqrt(np.mean((est[50:, :2] - states[50:, :2]) ** 2))
    assert rmse_kf < 0.5 * rmse_meas, f"filtered RMSE {rmse_kf:.3f} should beat raw measurements {rmse_meas:.3f}"
    rmse_vel = np.sqrt(np.mean((est[50:, 2:] - states[50:, 2:]) ** 2))
    assert rmse_vel < 0.6, f"velocity is never measured but should be inferred; RMSE {rmse_vel:.3f}"


def test_scalar_steady_state_gain():
    for q, r in ((0.1, 1.0), (2.0, 0.5)):
        one = np.ones((1, 1))
        kf = m.KalmanFilter(one, one, q * one, r * one, np.zeros(1), 10.0 * one)
        z = np.random.default_rng(3).normal(size=200)
        for zt in z:
            kf.predict()
            kf.update(np.array([zt]))
        P_prior = (q + np.sqrt(q**2 + 4 * q * r)) / 2
        K_ss = P_prior / (P_prior + r)
        np.testing.assert_allclose(np.ravel(kf.K)[0], K_ss, rtol=1e-8, err_msg=f"steady-state gain for q={q}, r={r}")


def test_static_state_equals_batch_bayesian_posterior():
    # F = I, Q = 0: the filter must reproduce the exact Gaussian posterior given all measurements.
    rng = np.random.default_rng(4)
    n, mdim, T = 3, 2, 6
    H = [rng.normal(size=(mdim, n)) for _ in range(T)]
    R = random_spd(rng, mdim, 0.3)
    x0, P0 = rng.normal(size=n), random_spd(rng, n)
    x_true = rng.normal(size=n)
    zs = [Ht @ x_true + rng.multivariate_normal(np.zeros(mdim), R) for Ht in H]
    kf = m.KalmanFilter(np.eye(n), H[0], np.zeros((n, n)), R, x0, P0)
    for Ht, z in zip(H, zs):
        kf.H = Ht  # time-varying observation model
        kf.predict()
        kf.update(z)
    Rinv, P0inv = np.linalg.inv(R), np.linalg.inv(P0)
    precision = P0inv + sum(Ht.T @ Rinv @ Ht for Ht in H)
    cov = np.linalg.inv(precision)
    mean = cov @ (P0inv @ x0 + sum(Ht.T @ Rinv @ z for Ht, z in zip(H, zs)))
    np.testing.assert_allclose(kf.x, mean, rtol=1e-8, atol=1e-10, err_msg="posterior mean != batch Bayes")
    np.testing.assert_allclose(kf.P, cov, rtol=1e-8, atol=1e-10, err_msg="posterior covariance != batch Bayes")
