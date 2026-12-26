import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

PI = np.pi


def wrap(a):
    """Angles to (-pi, pi], elementwise."""
    return np.angle(np.exp(1j * np.asarray(a, dtype=float)))


def ref_fk(q, L):
    """Independent reference: a chain of SE(2) transforms, each 'rotate by q_i, then move L_i along x'."""
    T = np.eye(3)
    pts = [T[:2, 2].copy()]
    for qi, li in zip(q, L):
        c, s = np.cos(qi), np.sin(qi)
        T = T @ np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]) @ np.array([[1.0, 0, li], [0, 1.0, 0], [0, 0, 1.0]])
        pts.append(T[:2, 2].copy())
    return np.array(pts), np.arctan2(T[1, 0], T[0, 0])


def ref_tip(q, L):
    return ref_fk(q, L)[0][-1]


def ref_jacobian(q, L):
    """Reference Jacobian: J[:, j] = sum_{i >= j} L_i (-sin theta_i, cos theta_i)."""
    th = np.cumsum(q)
    L = np.asarray(L, dtype=float)
    cols = [np.sum(L[j:] * np.stack([-np.sin(th[j:]), np.cos(th[j:])]), axis=1) for j in range(len(q))]
    return np.stack(cols, axis=1)


def dls_step(q, L, target, lam, max_err=None):
    e = np.asarray(target, dtype=float) - ref_tip(q, L)
    if max_err is not None and np.linalg.norm(e) > max_err:
        e = e * max_err / np.linalg.norm(e)
    J = ref_jacobian(q, L)
    return J.T @ np.linalg.solve(J @ J.T + lam**2 * np.eye(2), e)


# ---------------------------------------------------------------- forward kinematics


def test_forward_kinematics_hand_checked():
    s2 = np.sqrt(2.0)
    cases = [
        # q, L, joints, pose
        ([0.0, 0.0], [1.0, 1.0], [[0, 0], [1, 0], [2, 0]], [2, 0, 0]),
        ([PI / 2, PI / 2], [2.0, 1.0], [[0, 0], [0, 2], [-1, 2]], [-1, 2, PI]),
        ([PI / 2, 0.0], [1.0, 1.0], [[0, 0], [0, 1], [0, 2]], [0, 2, PI / 2]),
        ([PI / 4, -PI / 2], [s2, s2], [[0, 0], [1, 1], [2, 0]], [2, 0, -PI / 4]),
        ([PI / 3], [2.0], [[0, 0], [1, np.sqrt(3)]], [1, np.sqrt(3), PI / 3]),
    ]
    for q, L, want_joints, want_pose in cases:
        joints, pose = m.forward_kinematics(q, L)
        joints, pose = np.asarray(joints, dtype=float), np.asarray(pose, dtype=float)
        assert joints.shape == (len(q) + 1, 2), f"joints must be (n+1, 2) = {(len(q) + 1, 2)}, got {joints.shape}"
        assert pose.shape == (3,), f"pose must be (x, y, phi) of shape (3,), got {pose.shape}"
        np.testing.assert_allclose(joints, want_joints, atol=1e-12,
                                   err_msg=f"forward_kinematics(q={q}, L={L}) joints (angles are RELATIVE: cumsum)")
        np.testing.assert_allclose(pose[:2], want_pose[:2], atol=1e-12, err_msg=f"tip for q={q}, L={L}")
        assert abs(wrap(pose[2] - want_pose[2])) < 1e-12, (
            f"phi for q={q}: got {pose[2]}, expected {want_pose[2]} (mod 2 pi): the absolute angle sum(q)"
        )


def test_forward_kinematics_matches_transform_chain():
    rng = np.random.default_rng(0)
    for n in range(1, 7):
        for _ in range(3):
            q, L = rng.uniform(-2 * PI, 2 * PI, n), rng.uniform(0.2, 2.0, n)
            joints, pose = m.forward_kinematics(q, L)
            want_joints, want_phi = ref_fk(q, L)
            np.testing.assert_allclose(joints, want_joints, atol=1e-12, err_msg=f"n={n}, q={q}, L={L}")
            np.testing.assert_allclose(np.asarray(pose)[:2], want_joints[-1], atol=1e-12,
                                       err_msg="pose[:2] must equal the last joint (the tip)")
            assert abs(wrap(pose[2] - want_phi)) < 1e-10, f"phi = {pose[2]}, expected {want_phi} (mod 2 pi)"


# ---------------------------------------------------------------- Jacobian


def test_jacobian_hand_checked():
    J = np.asarray(m.jacobian([0.0, 0.0], [1.0, 1.0]), dtype=float)
    assert J.shape == (2, 2), f"J must be (2, n), got {J.shape}"
    np.testing.assert_allclose(J, [[0, 0], [2, 1]], atol=1e-12,
                               err_msg="straight arm along x: each joint pushes the tip up by its distance to the tip")
    np.testing.assert_allclose(m.jacobian([0.0, PI / 2], [1.0, 1.0]), [[-1, -1], [1, 0]], atol=1e-12,
                               err_msg="jacobian([0, pi/2], [1, 1])")
    rng = np.random.default_rng(1)
    for _ in range(5):
        q, L = rng.uniform(-PI, PI, 2), rng.uniform(0.3, 2.0, 2)
        det = np.linalg.det(m.jacobian(q, L))
        np.testing.assert_allclose(det, L[0] * L[1] * np.sin(q[1]), atol=1e-12,
                                   err_msg=f"2-link: det J = L1 L2 sin(q2) for q={q}, L={L}")


def test_jacobian_matches_central_differences():
    rng = np.random.default_rng(2)
    h = 1e-6
    for n in range(1, 7):
        for _ in range(3):
            q, L = rng.uniform(-PI, PI, n), rng.uniform(0.2, 2.0, n)
            J = np.asarray(m.jacobian(q, L), dtype=float)
            assert J.shape == (2, n), f"J must be (2, n) = {(2, n)}, got {J.shape}"
            fd = np.stack([(ref_tip(q + h * d, L) - ref_tip(q - h * d, L)) / (2 * h) for d in np.eye(n)], axis=1)
            np.testing.assert_allclose(J, fd, atol=1e-7, err_msg=f"J vs central differences, n={n}, q={q}, L={L}")


# ---------------------------------------------------------------- inverse kinematics


def test_ik_single_step_is_the_damped_least_squares_update():
    cases = [
        # q0, L, target, lam, max_err
        ([0.3, 1e-6], [1.0, 1.0], [1.0, 0.5], 0.05, None),  # almost straight: pseudo-inverse step ~ 1e6 rad
        ([0.2, 0.4, -0.3], [1.0, 0.8, 0.5], [0.5, 1.5], 0.5, None),  # large lam: lam vs lam^2 matters
        ([0.2, 0.4, -0.3], [1.0, 0.8, 0.5], [0.5, 1.5], 0.1, 0.05),  # ||e|| > max_err: clamped
        ([0.2, 0.4, -0.3], [1.0, 0.8, 0.5], [1.7, 0.9], 0.1, 10.0),  # ||e|| < max_err: not clamped
    ]
    for q0, L, target, lam, max_err in cases:
        q0 = np.array(q0)
        q0_before = q0.copy()
        got = m.ik_damped_least_squares(np.array(target), q0, np.array(L), lam=lam, iters=1, tol=1e-12,
                                        max_err=max_err)
        np.testing.assert_array_equal(q0, q0_before, err_msg="ik_damped_least_squares must not modify q0 in place")
        got = np.asarray(got, dtype=float)
        assert got.shape == q0.shape, f"return q of shape {q0.shape}, got {got.shape}"
        want = q0 + dls_step(q0, L, target, lam, max_err)
        assert np.abs(wrap(got - want)).max() < 1e-9, (
            f"one iteration from q0={q0_before}, L={L}, target={target}, lam={lam}, max_err={max_err}: got {got}, "
            f"expected q0 + J^T (J J^T + lam^2 I)^-1 e = {want}"
        )
        e = np.linalg.norm(np.asarray(target) - ref_tip(q0, L))
        if max_err is not None:
            e = min(e, max_err)
        step = np.linalg.norm(wrap(got - q0))
        assert step <= e / (2 * lam) + 1e-9, f"DLS steps satisfy ||dq|| <= ||e|| / (2 lam) = {e / (2 * lam)}, got {step}"


def test_ik_reaches_reachable_targets():
    L = np.array([1.0, 1.0])
    q = m.ik_damped_least_squares(np.array([1.2, 0.3]), np.zeros(2), L)  # defaults, singular straight start
    err = np.linalg.norm(ref_tip(q, L) - [1.2, 0.3])
    assert err < 1e-8, f"docstring example: tip {ref_tip(q, L)} is {err:.2e} from (1.2, 0.3) (q = {q})"

    rng = np.random.default_rng(3)
    for _ in range(25):
        n = int(rng.integers(2, 6))
        L = rng.uniform(0.3, 1.5, n)
        q_true, q0 = rng.uniform(-PI, PI, n), rng.uniform(-PI, PI, n)
        target = ref_tip(q_true, L)
        q = m.ik_damped_least_squares(target, q0, L, lam=0.1, iters=500, tol=1e-10, max_err=0.2)
        err = np.linalg.norm(ref_tip(q, L) - target)
        assert err < 1e-8, f"n={n}, L={L}, target={target}, q0={q0}: final tip error {err:.2e} (q = {q})"


def test_ik_singular_targets_and_starts():
    L = np.array([1.0, 1.0])
    # target at the base: the only solutions are folded (q2 = pi), a singular configuration
    q = m.ik_damped_least_squares(np.zeros(2), np.array([0.3, 0.5]), L, lam=0.1)
    assert np.all(np.isfinite(q)), f"non-finite angles {q}"
    assert np.linalg.norm(ref_tip(q, L)) < 1e-8, f"target (0, 0): tip ends at {ref_tip(q, L)}"
    assert abs(np.cos(q[1]) + 1.0) < 1e-6, f"reaching the base with L = (1, 1) needs q2 = pi, got {q[1]}"

    # target on the outer boundary: reachable only by the fully stretched (singular) arm
    q = m.ik_damped_least_squares(np.array([2.0, 0.0]), np.array([0.5, 0.5]), L, lam=0.1, iters=500)
    assert np.all(np.isfinite(q)), f"non-finite angles {q}"
    err = np.linalg.norm(ref_tip(q, L) - [2.0, 0.0])
    assert err < 1e-3, f"boundary target (2, 0): tip {ref_tip(q, L)}, error {err:.2e}"
    assert abs(wrap(q[1])) < 0.05, f"the arm should end (almost) straight, q2 = {q[1]}"

    # exactly singular start with a purely radial error: J J^T is singular, J J^T + lam^2 I is not
    q = m.ik_damped_least_squares(np.array([1.0, 0.0]), np.zeros(2), L, lam=0.1, iters=20)
    assert np.all(np.isfinite(q)), f"straight start, target (1, 0): got {q}; did you drop the lam^2 I term?"


def test_ik_unreachable_targets():
    # pure DLS (no clamping): may wander, but every step stays finite and bounded by ||e|| / (2 lam)
    L, target, lam = np.array([1.0, 1.0]), np.array([3.0, 0.5]), 0.1
    q = np.array([0.4, 0.8])
    for k in range(60):
        q_new = np.asarray(m.ik_damped_least_squares(target, q, L, lam=lam, iters=1), dtype=float)
        assert np.all(np.isfinite(q_new)), f"step {k}: non-finite angles {q_new}"
        bound = np.linalg.norm(target - ref_tip(q, L)) / (2 * lam)
        step = np.linalg.norm(wrap(q_new - q))
        assert step <= bound + 1e-9, f"step {k} from q={q}: ||dq|| = {step:.3f} > ||e|| / (2 lam) = {bound:.3f}"
        q = q_new
    q = m.ik_damped_least_squares(target, np.array([0.4, 0.8]), L, lam=lam, iters=300)
    assert np.all(np.isfinite(q)), f"unreachable target {target}: non-finite angles {q}"

    # with clamping the iteration settles on the least-squares pose: the arm pointing at the target
    cases = [
        # L, target, q0, best reachable tip
        ([1.0, 1.0], [3.0, 0.0], [0.4, 0.8], [2.0, 0.0]),  # beyond reach: stretched towards the target
        ([1.0, 0.8, 0.5], [-2.0, 4.0], [0.1, 0.2, 0.3], 2.3 * np.array([-1.0, 2.0]) / np.sqrt(5)),
        ([1.0, 0.4], [0.3, 0.1], [0.3, 2.0], 0.6 * np.array([3.0, 1.0]) / np.sqrt(10)),  # inside the hole
    ]
    for L, target, q0, best in cases:
        q = m.ik_damped_least_squares(np.array(target), np.array(q0), np.array(L), lam=0.3, iters=500, max_err=0.1)
        assert np.all(np.isfinite(q)), f"unreachable target {target}: non-finite angles {q}"
        tip = ref_tip(q, L)
        assert np.linalg.norm(tip - best) < 1e-4, (
            f"L={L}, unreachable target {target}, lam=0.3, max_err=0.1: tip {tip}, expected the closest "
            f"reachable point {best}"
        )
