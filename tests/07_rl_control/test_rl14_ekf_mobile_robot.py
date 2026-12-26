import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

PI = np.pi
LANDMARKS = np.array([[2.0, 3.0], [-3.0, 8.0], [6.0, 9.0], [-4.0, 1.0]])
CHI2_8_999 = 26.12  # 99.9% quantile of chi^2 with 8 degrees of freedom (2 x 4 landmarks)


# ----------------------------------------------------------------------------- references


def ref_wrap(a):
    return np.arctan2(np.sin(a), np.cos(a))


def ref_f(s, u, dt):
    x, y, th = s
    v, w = u
    return np.array([x + v * dt * np.cos(th), y + v * dt * np.sin(th), ref_wrap(th + w * dt)])


def ref_F(s, u, dt):
    th, v = s[2], u[0]
    return np.array([[1.0, 0.0, -v * dt * np.sin(th)], [0.0, 1.0, v * dt * np.cos(th)], [0.0, 0.0, 1.0]])


def ref_h(s, L):
    L = np.asarray(L, dtype=float).reshape(-1, 2)
    d = L - s[:2]
    return np.stack([np.hypot(d[:, 0], d[:, 1]), ref_wrap(np.arctan2(d[:, 1], d[:, 0]) - s[2])], axis=1)


def ref_H(s, L):
    rows = []
    for lx, ly in np.asarray(L, dtype=float).reshape(-1, 2):
        dx, dy = lx - s[0], ly - s[1]
        q = dx * dx + dy * dy
        rows.append([-dx / np.sqrt(q), -dy / np.sqrt(q), 0.0])
        rows.append([dy / q, -dx / q, -1.0])
    return np.array(rows)


def ref_update(x, P, R, L, z):
    L = np.asarray(L, dtype=float).reshape(-1, 2)
    H = ref_H(x, L)
    y = np.asarray(z, dtype=float).ravel() - ref_h(x, L).ravel()
    y[1::2] = ref_wrap(y[1::2])
    R_all = np.zeros((2 * len(L), 2 * len(L)))
    for k in range(len(L)):
        R_all[2 * k : 2 * k + 2, 2 * k : 2 * k + 2] = R
    S = H @ P @ H.T + R_all
    K = P @ H.T @ np.linalg.inv(S)
    x_new = x + K @ y
    x_new[2] = ref_wrap(x_new[2])
    return x_new, (np.eye(3) - K @ H) @ P, y, S


def random_spd(rng, n, scale=1.0):
    A = rng.normal(size=(n, n))
    return scale * (A @ A.T + n * np.eye(n)) / n


def fd_jacobian(fun, s, eps=1e-6, angle_rows=()):
    """Central finite differences; rows listed in angle_rows are differenced on the circle."""
    s = np.asarray(s, dtype=float)
    cols = []
    for j in range(len(s)):
        e = np.zeros_like(s)
        e[j] = eps
        diff = np.ravel(fun(s + e)) - np.ravel(fun(s - e))
        for i in angle_rows:
            diff[i] = ref_wrap(diff[i])
        cols.append(diff / (2 * eps))
    return np.stack(cols, axis=1)


def simulate(n_steps, dt, rng, sig_v, sig_w, sig_r, sig_b, x0=(0.0, 0.0, 0.0)):
    """True states (n, 3), noisy odometry (n, 2), noisy measurements (n, K, 2).

    states[t] = f(states[t - 1], u_true[t]); odom[t] = u_true[t] + noise; meas[t] observed at states[t].
    """
    s = np.array(x0, dtype=float)
    states, odom, meas = np.empty((n_steps, 3)), np.empty((n_steps, 2)), np.empty((n_steps, len(LANDMARKS), 2))
    for t in range(n_steps):
        u = np.array([1.0 + 0.3 * np.sin(0.05 * t), 0.25])  # loops around the landmarks
        s = ref_f(s, u, dt)
        states[t] = s
        odom[t] = u + rng.normal(scale=[sig_v, sig_w])
        z = ref_h(s, LANDMARKS)
        z[:, 0] += rng.normal(scale=sig_r, size=len(LANDMARKS))
        z[:, 1] = ref_wrap(z[:, 1] + rng.normal(scale=sig_b, size=len(LANDMARKS)))
        meas[t] = z
    return states, odom, meas


def assert_angle_close(got, want, atol, msg=""):
    err = np.max(np.abs(ref_wrap(np.asarray(got) - np.asarray(want))))
    assert err <= atol, f"{msg}: angles differ by {err:.3g} rad (got {got}, expected {want})"


def assert_in_range(a, msg=""):
    a = np.asarray(a, dtype=float)
    assert np.all((a >= -PI - 1e-12) & (a <= PI + 1e-12)), f"{msg}: {a} is not wrapped to [-pi, pi]"


# ----------------------------------------------------------------------------- building blocks


def test_wrap_angle():
    for a, want in ((3 * PI / 2, -PI / 2), (-3 * PI / 2, PI / 2), (0.3 + 10 * PI, 0.3), (-0.3 - 4 * PI, -0.3),
                    (1.0, 1.0), (0.0, 0.0)):
        got = m.wrap_angle(a)
        np.testing.assert_allclose(float(got), want, atol=1e-12, err_msg=f"wrap_angle({a})")
    a = np.random.default_rng(0).uniform(-50, 50, size=(4, 5))
    got = np.asarray(m.wrap_angle(a))
    assert got.shape == a.shape, f"wrap_angle must work element-wise: shape {got.shape}, expected {a.shape}"
    assert_in_range(got, "wrap_angle(array)")
    np.testing.assert_allclose(np.cos(got), np.cos(a), atol=1e-9, err_msg="wrap_angle changed the angle itself")
    np.testing.assert_allclose(np.sin(got), np.sin(a), atol=1e-9, err_msg="wrap_angle changed the angle itself")


def test_motion_model_examples():
    np.testing.assert_allclose(m.motion_model([1.0, 2.0, PI / 2], [2.0, 0.5], 0.1), [1.0, 2.2, PI / 2 + 0.05],
                               atol=1e-12)
    got = m.motion_model(np.array([0.0, 0.0, 3.1]), np.array([0.0, 1.0]), 0.1)
    np.testing.assert_allclose(got, [0.0, 0.0, 3.2 - 2 * PI], atol=1e-12, err_msg="theta must be wrapped")
    rng = np.random.default_rng(1)
    for _ in range(20):
        s = np.array([*rng.normal(size=2), rng.uniform(-3.0, 3.0)])
        u, dt = np.array([rng.uniform(-2, 2), rng.uniform(-3, 3)]), rng.uniform(0.01, 0.5)
        got = np.asarray(m.motion_model(s, u, dt))
        want = ref_f(s, u, dt)
        np.testing.assert_allclose(got[:2], want[:2], atol=1e-12,
                                   err_msg=f"motion_model({s}, {u}, {dt}): Euler step with the heading at the START")
        assert_angle_close(got[2], want[2], 1e-12, f"motion_model({s}, {u}, {dt}) theta")
        assert_in_range(got[2], "motion_model theta")


def test_motion_jacobian_example_and_finite_differences():
    np.testing.assert_allclose(m.motion_jacobian([0.0, 0.0, 0.0], [1.0, 0.0], 0.5),
                               [[1, 0, 0], [0, 1, 0.5], [0, 0, 1]], atol=1e-12)
    rng = np.random.default_rng(2)
    for _ in range(20):
        s = np.array([*rng.normal(size=2), rng.uniform(-3.0, 3.0)])
        u, dt = np.array([rng.uniform(-2, 2), rng.uniform(-3, 3)]), rng.uniform(0.01, 0.5)
        got = np.asarray(m.motion_jacobian(s, u, dt))
        assert got.shape == (3, 3), f"motion_jacobian must be (3, 3), got {got.shape}"
        want = fd_jacobian(lambda st: ref_f(st, u, dt), s, angle_rows=(2,))
        np.testing.assert_allclose(got, want, atol=1e-6,
                                   err_msg=f"motion_jacobian({s}, {u}, {dt}) vs finite differences of f")


def test_measurement_model_examples():
    np.testing.assert_allclose(m.measurement_model([0.0, 0.0, PI / 2], [[3.0, 4.0]]),
                               [[5.0, np.arctan2(4, 3) - PI / 2]], atol=1e-12)
    got = np.asarray(m.measurement_model(np.array([0.0, 0.0, 3.0]), np.array([[-5.0, -0.5]])))
    np.testing.assert_allclose(got, [[np.hypot(5.0, 0.5), 0.24126131]], atol=1e-7,
                               err_msg="landmark just behind-left of a robot facing ~180 deg: wrap the bearing")
    rng = np.random.default_rng(3)
    for _ in range(20):
        s = np.array([*rng.normal(size=2), rng.uniform(-PI, PI)])
        got = np.asarray(m.measurement_model(s, LANDMARKS))
        want = ref_h(s, LANDMARKS)
        assert got.shape == (4, 2), f"measurement_model must return (K, 2) = (4, 2), got {got.shape}"
        np.testing.assert_allclose(got[:, 0], want[:, 0], atol=1e-12, err_msg=f"ranges from {s}")
        assert_angle_close(got[:, 1], want[:, 1], 1e-12, f"bearings from {s}")
        assert_in_range(got[:, 1], "bearings")


def test_measurement_jacobian_finite_differences():
    rng = np.random.default_rng(4)
    for K in (1, 4):
        for _ in range(15):
            s = np.array([*rng.uniform(-1, 1, size=2), rng.uniform(-PI, PI)])
            L = LANDMARKS[:K] + rng.normal(scale=0.3, size=(K, 2))
            got = np.asarray(m.measurement_jacobian(s, L))
            assert got.shape == (2 * K, 3), f"measurement_jacobian with K={K} must be (2K, 3), got {got.shape}"
            want = fd_jacobian(lambda st: ref_h(st, L), s, angle_rows=tuple(range(1, 2 * K, 2)))
            np.testing.assert_allclose(
                got, want, atol=1e-5,
                err_msg=f"measurement_jacobian (rows range_0, bearing_0, range_1, ...) vs finite differences, s={s}")


# ----------------------------------------------------------------------------- the filter


def test_init_copies_inputs():
    x0, P0 = np.zeros(3), np.eye(3)
    ekf = m.EKF(x0, P0, 0.01 * np.eye(3), np.diag([0.01, 0.001]), LANDMARKS)
    assert ekf.y is None and ekf.S is None, "y and S should be None before the first update"
    ekf.update(ref_h(np.array([0.1, 0.0, 0.05]), LANDMARKS))
    ekf.predict(np.array([1.0, 0.5]), 0.1)
    assert np.all(x0 == 0) and np.all(P0 == np.eye(3)), "the caller's x0 / P0 were modified: copy them"


def test_predict_matches_formula():
    rng = np.random.default_rng(5)
    x0, P0, Q = np.array([1.0, -2.0, PI - 0.1]), random_spd(rng, 3, 0.2), random_spd(rng, 3, 0.01)
    u, dt = np.array([2.0, 3.0]), 0.2  # w dt = 0.6: the heading crosses pi and F changes a lot
    ekf = m.EKF(x0, P0, Q, np.diag([0.01, 0.001]), LANDMARKS)
    got = ekf.predict(u, dt)
    want_x = ref_f(x0, u, dt)
    np.testing.assert_allclose(ekf.x[:2], want_x[:2], atol=1e-12, err_msg="predicted position")
    assert_angle_close(ekf.x[2], want_x[2], 1e-12, "predicted heading")
    assert_in_range(ekf.x[2], "predicted heading")
    np.testing.assert_allclose(got, ekf.x, err_msg="predict must return the new self.x")
    F = ref_F(x0, u, dt)
    np.testing.assert_allclose(ekf.P, F @ P0 @ F.T + Q, rtol=1e-10, atol=1e-12,
                               err_msg="P <- F P F^T + Q with F evaluated at the estimate BEFORE the move")


def test_update_matches_formula():
    rng = np.random.default_rng(6)
    x0 = np.array([0.5, -0.2, 0.3])
    P0 = random_spd(rng, 3, 0.1)
    R = np.array([[0.05, 0.01], [0.01, 0.02]])  # correlated range/bearing noise, different variances
    truth = x0 + np.array([0.1, -0.05, 0.04])
    z = ref_h(truth, LANDMARKS) + rng.normal(scale=[0.1, 0.05], size=(4, 2))
    ekf = m.EKF(x0, P0, np.eye(3), R, LANDMARKS)
    got = ekf.update(z)
    want_x, want_P, want_y, want_S = ref_update(x0, P0, R, LANDMARKS, z)
    np.testing.assert_allclose(ekf.y, want_y, atol=1e-10, err_msg="innovation y = z.ravel() - h(x).ravel()")
    np.testing.assert_allclose(ekf.S, want_S, rtol=1e-9, atol=1e-12,
                               err_msg="S = H P H^T + block-diag(R, ..., R) in the interleaved order")
    np.testing.assert_allclose(ekf.x, want_x, rtol=1e-9, atol=1e-12, err_msg="posterior mean x + K y")
    np.testing.assert_allclose(ekf.P, want_P, rtol=1e-8, atol=1e-12,
                               err_msg="posterior covariance (Joseph form equals (I - K H) P for the optimal K)")
    np.testing.assert_allclose(got, ekf.x, err_msg="update must return the new self.x")


def test_bearing_innovation_is_wrapped():
    # A landmark almost straight behind the robot: predicted bearing pi - 0.01, measured -pi + 0.02.
    # The true difference is +0.03 rad, not -2 pi + 0.03.
    x0, P0, R = np.array([0.0, 0.0, 0.0]), np.diag([0.1, 0.1, 0.05]), np.diag([0.01, 0.001])
    L = np.array([[-5.0, 5.0 * np.tan(0.01)]])
    z_hat = ref_h(x0, L)
    z = np.array([[z_hat[0, 0], -PI + 0.02]])
    ekf = m.EKF(x0, P0, np.eye(3), R, L)
    ekf.update(z)
    assert abs(ekf.y[1]) < 0.1, f"bearing innovation {ekf.y[1]:.4f}: wrap y[1::2] to [-pi, pi] (expected ~0.03)"
    want_x, want_P, _, _ = ref_update(x0, P0, R, L, z)
    np.testing.assert_allclose(ekf.x, want_x, atol=1e-10, err_msg="update across the +-pi bearing cut")
    np.testing.assert_allclose(ekf.P, want_P, atol=1e-10)


def test_accurate_measurement_pulls_estimate_to_truth():
    truth = np.array([0.3, 0.8, 0.4])
    x0 = truth + np.array([0.15, -0.1, 0.08])
    P0 = np.diag([0.1, 0.1, 0.05])
    ekf = m.EKF(x0, P0, np.eye(3), np.diag([1e-8, 1e-8]), LANDMARKS)
    ekf.update(ref_h(truth, LANDMARKS))  # noise-free measurement, sensor trusted almost perfectly
    pos_err = np.linalg.norm(ekf.x[:2] - truth[:2])
    th_err = abs(ref_wrap(ekf.x[2] - truth[2]))
    assert pos_err < 0.02 and th_err < 0.01, (
        f"after one very accurate update the estimate {ekf.x} should be close to the truth {truth} "
        f"(position error {pos_err:.3g}, heading error {th_err:.3g}; prior error was 0.18 m, 0.08 rad)")
    assert np.max(np.linalg.eigvalsh(ekf.P)) < 1e-6, f"P should collapse after an accurate update: {ekf.P}"
    # The same across the +-pi heading cut: theta must come back wrapped.
    truth = np.array([0.3, 0.8, PI - 0.02])
    ekf = m.EKF(truth + np.array([0.05, 0.05, -0.05]), P0, np.eye(3), np.diag([1e-8, 1e-8]), LANDMARKS)
    ekf.update(ref_h(np.array([0.3, 0.8, -PI + 0.03]), LANDMARKS))  # true heading pi + 0.03
    assert_in_range(ekf.x[2], "heading after update")
    assert_angle_close(ekf.x[2], -PI + 0.03, 0.01, "heading after an accurate update across +-pi")


def run_filter(n_steps=300, seed=7):
    dt, sig_v, sig_w, sig_r, sig_b = 0.1, 0.2, 0.1, 0.1, 0.03
    rng = np.random.default_rng(seed)
    states, odom, meas = simulate(n_steps, dt, rng, sig_v, sig_w, sig_r, sig_b)
    Q = np.diag([(sig_v * dt) ** 2, (sig_v * dt) ** 2, (sig_w * dt) ** 2])
    R = np.diag([sig_r**2, sig_b**2])
    ekf = m.EKF(np.zeros(3), np.diag([1e-4, 1e-4, 1e-4]), Q, R, LANDMARKS)
    return dt, states, odom, meas, ekf


def test_ekf_beats_dead_reckoning_and_stays_consistent():
    dt, states, odom, meas, ekf = run_filter()
    n = len(states)
    est, dr = np.empty((n, 3)), np.empty((n, 3))
    s_dr = np.zeros(3)
    nees = []
    for t in range(n):
        s_dr = ref_f(s_dr, odom[t], dt)  # dead reckoning: integrate the noisy odometry only
        dr[t] = s_dr
        ekf.predict(odom[t], dt)
        est[t] = ekf.update(meas[t])
        P = np.asarray(ekf.P)
        assert np.allclose(P, P.T, atol=1e-12), f"step {t}: P is not symmetric"
        assert np.linalg.eigvalsh(P).min() > 0, f"step {t}: P is not positive definite"
        assert_in_range(est[t, 2], f"step {t}: heading")
        e = states[t] - est[t]
        e[2] = ref_wrap(e[2])
        nees.append(e @ np.linalg.solve(P, e))
    rmse_dr = np.sqrt(np.mean(np.sum((dr[:, :2] - states[:, :2]) ** 2, axis=1)))
    rmse_ekf = np.sqrt(np.mean(np.sum((est[:, :2] - states[:, :2]) ** 2, axis=1)))
    assert rmse_ekf < 0.25 * rmse_dr, (
        f"EKF position RMSE {rmse_ekf:.3f} m should be far below dead reckoning {rmse_dr:.3f} m")
    assert rmse_ekf < 0.1, f"EKF position RMSE {rmse_ekf:.3f} m is too large (range noise is 0.1 m, 4 landmarks)"
    mean_nees = float(np.mean(nees))
    assert mean_nees < 9.0, (
        f"mean NEES {mean_nees:.2f} should be ~3 (chi^2 with 3 dof) for a consistent filter: the filter is "
        f"overconfident (check Q, the Jacobians and where they are evaluated)")


def test_nis_flags_a_spoofed_landmark():
    dt, states, odom, meas, ekf = run_filter(n_steps=120, seed=8)
    nis = []
    for t in range(100):
        ekf.predict(odom[t], dt)
        ekf.update(meas[t])
        y, S = np.asarray(ekf.y), np.asarray(ekf.S)
        assert y.shape == (8,) and S.shape == (8, 8), f"y must be (2K,) = (8,), S (8, 8); got {y.shape}, {S.shape}"
        nis.append(y @ np.linalg.solve(S, y))
    nis = np.array(nis[10:])
    assert 3.0 < nis.mean() < 12.0, f"mean NIS {nis.mean():.2f} should be close to 2K = 8 on nominal data"
    assert np.mean(nis > CHI2_8_999) < 0.03, "too many nominal steps exceed the chi^2 99.9% threshold"
    ekf.predict(odom[100], dt)
    z = meas[100].copy()
    z[0, 0] += 1.5  # spoofed range to landmark 0 (1.5 m, 15 sigma)
    ekf.update(z)
    spoofed = float(ekf.y @ np.linalg.solve(ekf.S, ekf.y))
    assert spoofed > 3 * CHI2_8_999, (
        f"NIS {spoofed:.1f} of a spoofed measurement should be far above the chi^2 threshold {CHI2_8_999}")
