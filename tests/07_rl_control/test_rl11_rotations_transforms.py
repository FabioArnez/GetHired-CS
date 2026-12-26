import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

S2 = np.sqrt(0.5)
Q_Z90 = np.array([S2, 0.0, 0.0, S2])  # 90 degrees about z


def random_quats(rng, n):
    q = rng.normal(size=(n, 4))
    return q * rng.uniform(0.5, 2.0, size=(n, 1))  # deliberately NOT unit: implementations must normalize


def expm_skew(axis, angle, terms=40):
    """Matrix exponential of angle * [k]_x by its power series (independent of Rodrigues)."""
    k = np.asarray(axis, dtype=float) / np.linalg.norm(axis)
    W = angle * np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    out, term = np.eye(3), np.eye(3)
    for i in range(1, terms):
        term = term @ W / i
        out = out + term
    return out


def assert_same_rotation_quat(got, want, msg):
    got, want = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
    want = want / np.linalg.norm(want)
    err = min(np.abs(got - want).max(), np.abs(got + want).max())
    assert err < 1e-9, f"{msg}: got {got}, expected {want} (or its negative)"


def test_known_90_degree_rotations():
    np.testing.assert_allclose(m.quat_to_matrix(Q_Z90), [[0, -1, 0], [1, 0, 0], [0, 0, 1]], atol=1e-12,
                               err_msg="q = (cos 45, 0, 0, sin 45) is +90 deg about z")
    np.testing.assert_allclose(m.quat_rotate(Q_Z90, np.array([1.0, 0.0, 0.0])), [0, 1, 0], atol=1e-12,
                               err_msg="+90 deg about z maps the x-axis to the y-axis")
    Rx = m.axis_angle_to_matrix(np.array([1.0, 0.0, 0.0]), np.pi / 2)
    np.testing.assert_allclose(Rx, [[1, 0, 0], [0, 0, -1], [0, 1, 0]], atol=1e-12)
    np.testing.assert_allclose(Rx @ [0, 1, 0], [0, 0, 1], atol=1e-12, err_msg="+90 deg about x maps y to z")
    Ry = m.axis_angle_to_matrix(np.array([0.0, 2.0, 0.0]), np.pi / 2)  # unnormalized axis
    np.testing.assert_allclose(Ry @ [0, 0, 1], [1, 0, 0], atol=1e-12, err_msg="+90 deg about y maps z to x")


def test_quat_to_matrix_is_a_rotation():
    for q in random_quats(np.random.default_rng(0), 20):
        R = m.quat_to_matrix(q)
        np.testing.assert_allclose(R @ R.T, np.eye(3), atol=1e-12, err_msg=f"R R^T != I for q = {q}")
        np.testing.assert_allclose(np.linalg.det(R), 1.0, atol=1e-12, err_msg="det R must be +1")
        np.testing.assert_allclose(m.quat_to_matrix(-q), R, atol=1e-12, err_msg="q and -q are the same rotation")


def test_axis_angle_matches_matrix_exponential_and_quaternion():
    rng = np.random.default_rng(1)
    for _ in range(10):
        axis, angle = rng.normal(size=3), rng.uniform(-np.pi, np.pi)
        R = m.axis_angle_to_matrix(axis, angle)
        np.testing.assert_allclose(R, expm_skew(axis, angle), atol=1e-12, err_msg=f"axis {axis}, angle {angle}")
        k = axis / np.linalg.norm(axis)
        q = np.concatenate([[np.cos(angle / 2)], np.sin(angle / 2) * k])
        np.testing.assert_allclose(R, m.quat_to_matrix(q), atol=1e-12, err_msg="q = (cos t/2, sin t/2 k)")


def test_matrix_to_quat_round_trip():
    for q in random_quats(np.random.default_rng(2), 30):
        got = m.matrix_to_quat(m.quat_to_matrix(q))
        np.testing.assert_allclose(np.linalg.norm(got), 1.0, atol=1e-12, err_msg="return a unit quaternion")
        assert_same_rotation_quat(got, q, "round trip quat -> matrix -> quat")


def test_matrix_to_quat_near_180_degrees():
    # w = cos(angle / 2) ~ 0: dividing by w is unstable; every branch of Shepperd's method gets exercised
    cases = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, -2.0, 0.5])]
    for axis in cases:
        for angle in (np.pi, np.pi - 1e-7, -np.pi + 1e-9):
            R = expm_skew(axis, angle)
            got = m.matrix_to_quat(R)
            assert np.all(np.isfinite(got)), f"non-finite quaternion {got} for {angle:.9f} rad about {axis}"
            k = axis / np.linalg.norm(axis)
            assert_same_rotation_quat(got, np.concatenate([[np.cos(angle / 2)], np.sin(angle / 2) * k]),
                                      f"{angle:.9f} rad about {axis}")
    assert_same_rotation_quat(m.matrix_to_quat(np.diag([1.0, -1.0, -1.0])), [0, 1, 0, 0], "diag(1, -1, -1)")
    assert_same_rotation_quat(m.matrix_to_quat(np.eye(3)), [1, 0, 0, 0], "identity")


def test_quat_multiply():
    i, j, k = np.array([0.0, 1, 0, 0]), np.array([0.0, 0, 1, 0]), np.array([0.0, 0, 0, 1])
    np.testing.assert_allclose(m.quat_multiply(i, j), k, err_msg="Hamilton: i * j = k")
    np.testing.assert_allclose(m.quat_multiply(j, i), -k, err_msg="Hamilton: j * i = -k (non-commutative)")
    rng = np.random.default_rng(3)
    for q1, q2 in zip(random_quats(rng, 10), random_quats(rng, 10)):
        q1, q2 = q1 / np.linalg.norm(q1), q2 / np.linalg.norm(q2)
        np.testing.assert_allclose(m.quat_to_matrix(m.quat_multiply(q1, q2)),
                                   m.quat_to_matrix(q1) @ m.quat_to_matrix(q2), atol=1e-12,
                                   err_msg="R(q1 * q2) must equal R(q1) @ R(q2)")
        conj = q1 * np.array([1, -1, -1, -1])
        np.testing.assert_allclose(m.quat_multiply(q1, conj), [1, 0, 0, 0], atol=1e-12, err_msg="q * q^-1 = 1")


def test_quat_rotate_matches_matrix():
    rng = np.random.default_rng(4)
    for q in random_quats(rng, 10):
        R = m.quat_to_matrix(q)
        v = rng.normal(size=3)
        np.testing.assert_allclose(m.quat_rotate(q, v), R @ v, atol=1e-12)
        V = rng.normal(size=(7, 3))
        out = m.quat_rotate(q, V)
        assert out.shape == (7, 3), f"rotating (N, 3) row vectors must return (N, 3), got {out.shape}"
        np.testing.assert_allclose(out, V @ R.T, atol=1e-12)
        np.testing.assert_allclose(np.linalg.norm(out, axis=1), np.linalg.norm(V, axis=1), atol=1e-12,
                                   err_msg="rotations preserve lengths")


def test_homogeneous_transforms():
    rng = np.random.default_rng(5)
    Rz = m.quat_to_matrix(Q_Z90)
    T = m.make_transform(Rz, np.array([1.0, 2.0, 3.0]))
    assert T.shape == (4, 4)
    np.testing.assert_allclose(T[3], [0, 0, 0, 1], err_msg="last row of a homogeneous transform is [0, 0, 0, 1]")
    np.testing.assert_allclose(m.transform_points(T, np.array([[1.0, 0.0, 0.0]])), [[1.0, 3.0, 3.0]], atol=1e-12,
                               err_msg="rotate (1, 0, 0) to (0, 1, 0), then translate by (1, 2, 3)")
    for _ in range(5):
        T1 = m.make_transform(m.quat_to_matrix(rng.normal(size=4)), rng.normal(size=3))
        T2 = m.make_transform(m.quat_to_matrix(rng.normal(size=4)), rng.normal(size=3))
        Tinv = m.invert_transform(T1)
        np.testing.assert_allclose(Tinv, np.linalg.inv(T1), atol=1e-12)
        np.testing.assert_allclose(T1 @ Tinv, np.eye(4), atol=1e-12)
        p = rng.normal(size=(6, 3))
        np.testing.assert_allclose(m.transform_points(T1 @ T2, p), m.transform_points(T1, m.transform_points(T2, p)),
                                   atol=1e-12, err_msg="T1 @ T2 applies T2 first, then T1")
        np.testing.assert_allclose(m.transform_points(Tinv, m.transform_points(T1, p)), p, atol=1e-12)
