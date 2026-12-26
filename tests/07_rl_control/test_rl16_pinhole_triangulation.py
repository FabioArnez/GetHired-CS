import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

K = np.array([[500.0, 0, 320], [0, 480.0, 240], [0, 0, 1]])


def rot(axis, a):
    c, s = np.cos(a), np.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


R1, t1 = np.eye(3), np.zeros(3)
R2, t2 = rot("y", 0.15) @ rot("x", -0.05), np.array([-1.0, 0.1, 0.05])


def scene(n=30, seed=0):
    rng = np.random.default_rng(seed)
    return np.column_stack([rng.uniform(-2, 2, n), rng.uniform(-1.5, 1.5, n), rng.uniform(4, 10, n)])


def P(K_, R, t):
    return K_ @ np.hstack([R, t.reshape(3, 1)])


def test_project_example():
    K0 = np.array([[500.0, 0, 320], [0, 500, 240], [0, 0, 1]])
    uv, front = m.project(K0, np.eye(3), np.zeros(3), np.array([[0, 0, 2.0], [1, 0, 2], [0, 0, -1]]))
    np.testing.assert_allclose(uv[:2], [[320, 240], [570, 240]])
    assert list(front) == [True, True, False], f"in_front = {front}"
    got = m.backproject(K0, np.eye(3), np.zeros(3), np.array([[570.0, 240.0]]), np.array([2.0]))
    np.testing.assert_allclose(got, [[1, 0, 2]], atol=1e-9)


def test_project_matches_projection_matrix_with_pose():
    X = scene()
    uv, front = m.project(K, R2, t2, X)
    h = np.hstack([X, np.ones((len(X), 1))]) @ P(K, R2, t2).T
    np.testing.assert_allclose(uv, h[:, :2] / h[:, 2:3], rtol=1e-9)
    assert uv.shape == (len(X), 2) and front.shape == (len(X),) and front.dtype == bool
    assert front.all()


def test_project_translation_convention():
    # Xc = R X + t: shifting t by +1 in x moves the pixel right by fx / z
    uv0, _ = m.project(K, np.eye(3), np.zeros(3), np.array([[0.0, 0, 5]]))
    uv1, _ = m.project(K, np.eye(3), np.array([1.0, 0, 0]), np.array([[0.0, 0, 5]]))
    np.testing.assert_allclose(uv1 - uv0, [[100.0, 0]])


def test_points_behind_camera_flagged():
    X = np.array([[0.0, 0, 5], [0, 0, -5], [1, 1, 0.5], [1, 1, -0.5]])
    _, front = m.project(K, np.eye(3), np.zeros(3), X)
    assert list(front) == [True, False, True, False], f"in_front = {front}"
    # rotated pose: camera center C = -R^T t, optical axis in world = R^T [0, 0, 1]
    C, axis = -R2.T @ t2, R2.T @ np.array([0.0, 0, 1])
    _, f2 = m.project(K, R2, t2, np.stack([C + 3 * axis, C - 3 * axis]))
    assert list(f2) == [True, False], f"in_front = {f2}"


def test_round_trip():
    X = scene(20, 1)
    for R, t in ((R1, t1), (R2, t2)):
        uv, _ = m.project(K, R, t, X)
        depth = (X @ R.T + t)[:, 2]
        back = m.backproject(K, R, t, uv, depth)
        np.testing.assert_allclose(back, X, atol=1e-8)


def test_backproject_uses_z_depth_and_pose():
    uv = np.array([[100.0, 50.0], [400.0, 300.0]])
    d = np.array([3.0, 7.0])
    X = m.backproject(K, R2, t2, uv, d)
    Xc = X @ R2.T + t2
    np.testing.assert_allclose(Xc[:, 2], d, atol=1e-9)
    got, _ = m.project(K, R2, t2, X)
    np.testing.assert_allclose(got, uv, atol=1e-8)


def test_triangulate_exact_noiseless():
    X = scene(40, 2)
    P1, P2 = P(K, R1, t1), P(K, R2, t2)
    uv1, _ = m.project(K, R1, t1, X)
    uv2, _ = m.project(K, R2, t2, X)
    got = m.triangulate(P1, P2, uv1, uv2)
    assert got.shape == X.shape
    np.testing.assert_allclose(got, X, atol=1e-6)
    np.testing.assert_allclose(m.reprojection_error(P1, got, uv1), 0, atol=1e-6)


def test_triangulate_different_intrinsics_and_single_point():
    K2 = np.array([[700.0, 0, 300], [0, 650.0, 250], [0, 0, 1]])
    X = np.array([[0.5, -0.3, 6.0]])
    P1, P2 = P(K, R1, t1), P(K2, R2, t2)
    got = m.triangulate(P1, P2, m.project(K, R1, t1, X)[0], m.project(K2, R2, t2, X)[0])
    np.testing.assert_allclose(got, X, atol=1e-6)


def test_triangulate_with_pixel_noise():
    X = scene(200, 3)
    P1, P2 = P(K, R1, t1), P(K, R2, t2)
    rng = np.random.default_rng(4)
    uv1 = m.project(K, R1, t1, X)[0] + rng.normal(scale=0.5, size=(200, 2))
    uv2 = m.project(K, R2, t2, X)[0] + rng.normal(scale=0.5, size=(200, 2))
    got = m.triangulate(P1, P2, uv1, uv2)
    err3d = np.linalg.norm(got - X, axis=1)
    assert np.median(err3d) < 0.1, f"median 3D error {np.median(err3d):.3f} m too large for 0.5 px noise"
    r = m.reprojection_error(P1, got, uv1)
    assert np.median(r) < 1.5, f"median reprojection error {np.median(r):.2f} px"


def test_reprojection_error_values():
    X = scene(5, 5)
    P1 = P(K, R1, t1)
    uv = m.project(K, R1, t1, X)[0]
    shift = np.array([[3.0, 4.0]] * 5)
    got = m.reprojection_error(P1, X, uv + shift)
    assert got.shape == (5,)
    np.testing.assert_allclose(got, 5.0, atol=1e-9)
    np.testing.assert_allclose(m.reprojection_error(P1, X, uv), 0, atol=1e-9)
