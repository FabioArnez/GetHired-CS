import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def rollout_cost(A, B, Q, R, gains, x0, Qf=None):
    """Brute-force simulation: apply u_t = -gains[t] x_t and add up the quadratic cost."""
    x, J = np.array(x0, dtype=float), 0.0
    for K in gains:
        u = -K @ x
        J += x @ Q @ x + u @ R @ u
        x = A @ x + B @ u
    return J + (x @ Qf @ x if Qf is not None else 0.0)


def open_loop_optimum(A, B, Q, R, Qf, T, x0):
    """Solve for the whole control sequence at once: J(U) is a quadratic in the stacked controls."""
    n, mdim = B.shape
    Sx = np.zeros(((T + 1) * n, n))
    Su = np.zeros(((T + 1) * n, T * mdim))
    for t in range(T + 1):
        Sx[t * n:(t + 1) * n] = np.linalg.matrix_power(A, t)
        for k in range(t):
            Su[t * n:(t + 1) * n, k * mdim:(k + 1) * mdim] = np.linalg.matrix_power(A, t - 1 - k) @ B
    Qbar = np.zeros(((T + 1) * n, (T + 1) * n))
    for t in range(T):
        Qbar[t * n:(t + 1) * n, t * n:(t + 1) * n] = Q
    Qbar[T * n:, T * n:] = Qf
    Rbar = np.kron(np.eye(T), R)
    U = -np.linalg.solve(Su.T @ Qbar @ Su + Rbar, Su.T @ Qbar @ Sx @ x0)
    return U.reshape(T, mdim)


def dare_residual(A, B, Q, R, P):
    G = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
    return Q + A.T @ P @ A - A.T @ P @ B @ G - P


def unstable_system():
    A = np.array([[1.2, 0.3, 0.0], [0.0, 0.9, 0.5], [0.1, 0.0, 1.05]])
    B = np.array([[0.0, 1.0], [1.0, 0.0], [0.5, 0.5]])
    return A, B, np.eye(3), np.diag([0.5, 2.0])


def test_scalar_golden_ratio():
    one = np.ones((1, 1))
    K, P = m.lqr_infinite_horizon(one, one, one, one)
    phi = (1 + np.sqrt(5)) / 2
    np.testing.assert_allclose(P, [[phi]], rtol=1e-8, err_msg="A = B = Q = R = 1: P is the golden ratio")
    np.testing.assert_allclose(K, [[phi / (1 + phi)]], rtol=1e-8)
    K1, P1 = m.lqr_finite_horizon(one, one, one, one, np.zeros((1, 1)), T=1)
    np.testing.assert_allclose(K1, [[[0.0]]], err_msg="T = 1, Qf = 0: the last control only costs, K = 0")
    np.testing.assert_allclose(P1, [[[1.0]], [[0.0]]])


def test_finite_horizon_shapes_and_cost_to_go():
    A, B = m.double_integrator(0.1)
    Q, R, Qf, T = np.diag([1.0, 0.1]), np.array([[0.01]]), np.diag([10.0, 1.0]), 50
    K, P = m.lqr_finite_horizon(A, B, Q, R, Qf, T)
    assert K.shape == (T, 1, 2) and P.shape == (T + 1, 2, 2), f"got K {K.shape}, P {P.shape}"
    np.testing.assert_allclose(P[T], Qf, err_msg="P[T] must be Qf")
    for x0 in (np.array([1.0, 0.0]), np.array([-2.0, 3.0])):
        J = rollout_cost(A, B, Q, R, K, x0, Qf)
        np.testing.assert_allclose(J, x0 @ P[0] @ x0, rtol=1e-9,
                                   err_msg=f"simulated cost from x0={x0} must equal x0^T P[0] x0")


def test_finite_horizon_matches_open_loop_least_squares():
    A, B, Q, R = unstable_system()
    Qf, T = 5 * np.eye(3), 8
    K, _ = m.lqr_finite_horizon(A, B, Q, R, Qf, T)
    x0 = np.array([1.0, -1.0, 0.5])
    U_star = open_loop_optimum(A, B, Q, R, Qf, T, x0)
    x = x0.copy()
    for t in range(T):
        u = -K[t] @ x
        np.testing.assert_allclose(u, U_star[t], rtol=1e-7, atol=1e-9,
                                   err_msg=f"step {t}: feedback control != optimal open-loop control")
        x = A @ x + B @ u


def test_finite_horizon_beats_perturbed_gains():
    A, B = m.double_integrator(0.1)
    Q, R, Qf, T = np.diag([1.0, 0.1]), np.array([[0.01]]), np.diag([10.0, 1.0]), 30
    K, _ = m.lqr_finite_horizon(A, B, Q, R, Qf, T)
    x0 = np.array([1.0, 0.5])
    J_opt = rollout_cost(A, B, Q, R, K, x0, Qf)
    rng = np.random.default_rng(0)
    for _ in range(20):
        J_pert = rollout_cost(A, B, Q, R, K + 0.05 * rng.normal(size=K.shape) * np.abs(K).max(), x0, Qf)
        assert J_pert >= J_opt - 1e-10, f"perturbed gains gave a lower cost ({J_pert:.6f} < {J_opt:.6f})"


def test_infinite_horizon_solves_dare_and_stabilises():
    for name, (A, B, Q, R) in (
        ("double integrator", (*m.double_integrator(0.1), np.diag([1.0, 0.1]), np.array([[0.01]]))),
        ("unstable 3-state system", unstable_system()),
    ):
        K, P = m.lqr_infinite_horizon(A, B, Q, R)
        assert K.shape == (B.shape[1], A.shape[0]) and P.shape == A.shape, f"{name}: got K {K.shape}, P {P.shape}"
        res = np.abs(dare_residual(A, B, Q, R, P)).max()
        assert res < 1e-7 * max(1.0, np.abs(P).max()), f"{name}: DARE residual {res:.2e}"
        np.testing.assert_allclose(P, P.T, atol=1e-9, err_msg=f"{name}: P must be symmetric")
        rho = np.abs(np.linalg.eigvals(A - B @ K)).max()
        assert rho < 1.0, f"{name}: closed loop A - B K has spectral radius {rho:.4f} >= 1 (check the sign of u)"
        np.testing.assert_allclose(K, np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A), rtol=1e-8,
                                   err_msg=f"{name}: K must be the gain of the returned P")


def test_infinite_horizon_is_the_limit_of_finite_horizon():
    A, B, Q, R = unstable_system()
    K_inf, P_inf = m.lqr_infinite_horizon(A, B, Q, R)
    K_fin, P_fin = m.lqr_finite_horizon(A, B, Q, R, np.zeros((3, 3)), T=300)
    np.testing.assert_allclose(K_fin[0], K_inf, rtol=1e-6, atol=1e-9)
    np.testing.assert_allclose(P_fin[0], P_inf, rtol=1e-6, atol=1e-9)


def test_infinite_horizon_cost_and_perturbations():
    A, B = m.double_integrator(0.1)
    Q, R = np.diag([1.0, 0.1]), np.array([[0.01]])
    K, P = m.lqr_infinite_horizon(A, B, Q, R)
    x0 = np.array([1.0, -0.5])
    J = rollout_cost(A, B, Q, R, [K] * 2000, x0)
    np.testing.assert_allclose(J, x0 @ P @ x0, rtol=1e-6, err_msg="long-horizon simulated cost != x0^T P x0")
    rng = np.random.default_rng(1)
    for _ in range(20):
        Kp = K + 0.1 * rng.normal(size=K.shape) * np.abs(K)
        assert rollout_cost(A, B, Q, R, [Kp] * 2000, x0) > J, "a perturbed stationary gain should cost more"
