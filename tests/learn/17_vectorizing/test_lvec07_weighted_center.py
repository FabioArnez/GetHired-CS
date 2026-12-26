import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(points, weights, center):
    n, d = points.shape
    loss, grad = 0.0, np.zeros(d)
    for i in range(n):
        for j in range(d):
            diff = center[j] - points[i, j]
            loss += weights[i] * diff * diff
            grad[j] += 2 * weights[i] * diff
    return loss, grad


def check(points, weights, center):
    points, weights, center = (np.array(a, dtype=float) for a in (points, weights, center))
    label = f"center_loss(points {points.shape}, weights {weights.tolist()}, center {center.tolist()})"
    loss, grad = m.center_loss(points, weights, center)
    want_loss, want = reference(points, weights, center)
    assert np.shape(grad) == center.shape, f"{label}: the gradient has shape {np.shape(grad)}, expected {center.shape}, the shape of center"
    assert np.isclose(loss, want_loss), f"{label}: loss {loss}, expected {want_loss}"
    assert np.allclose(grad, want), f"{label}: gradient {np.asarray(grad).tolist()}, expected {want.tolist()}"


def test_example():
    check([[0, 0], [2, 4], [4, 2]], [1, 2, 1], [1, 1])


def test_one_point():
    check([[1.0, -2.0, 0.5]], [3.0], [0.0, 0.0, 0.0])


def test_as_many_points_as_axes():
    # with n = d a sum over the wrong axis has the right shape
    check([[1, 2, 3], [4, 5, 6], [7, 8, 10]], [1, 10, 100], [0, 1, 2])


def test_random_tables():
    rng = np.random.default_rng(0)
    for _ in range(40):
        n, d = rng.integers(1, 7), rng.integers(1, 6)
        check(rng.normal(size=(n, d)), rng.uniform(0, 3, size=n), rng.normal(size=d))


def test_gradient_vanishes_at_the_weighted_mean():
    rng = np.random.default_rng(1)
    points, weights = rng.normal(size=(6, 3)), rng.uniform(0.5, 2, size=6)
    best = np.average(points, axis=0, weights=weights)
    _, grad = m.center_loss(points, weights, best)
    assert np.shape(grad) == (3,), f"the gradient has shape {np.shape(grad)}, expected (3,)"
    assert np.allclose(grad, 0, atol=1e-12), f"at the weighted mean of the points the gradient must be 0, got {np.asarray(grad).tolist()}"
