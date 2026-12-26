import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference_cross_entropy(z, y):
    # naive but fine for moderate logits
    p = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
    return -np.mean([np.log(p[i, y[i]]) for i in range(len(y))])


def reference_grad(z, y):
    p = np.exp(z - z.max(axis=1, keepdims=True))
    p /= p.sum(axis=1, keepdims=True)
    t = np.zeros_like(z)
    for i, c in enumerate(y):
        t[i, c] = 1.0
    return (p - t) / len(y)


def test_one_hot():
    got = m.one_hot(np.array([2, 0]), 3)
    np.testing.assert_array_equal(got, [[0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])
    assert got.dtype == np.float64, f"one_hot should return float64, got {got.dtype}"
    y = np.array([1, 1, 4, 0])
    got = m.one_hot(y, 5)
    assert got.shape == (4, 5), f"one_hot(y of length 4, 5) has shape {got.shape}, expected (4, 5)"
    np.testing.assert_array_equal(got.argmax(axis=1), y)
    np.testing.assert_array_equal(got.sum(axis=1), 1.0)
    empty = m.one_hot(np.array([], dtype=int), 3)
    assert empty.shape == (0, 3), f"one_hot of an empty label array should have shape (0, 3), got {empty.shape}"


def test_cross_entropy_examples():
    got = m.cross_entropy(np.zeros((4, 10)), np.array([0, 1, 2, 3]))
    np.testing.assert_allclose(got, np.log(10.0), rtol=1e-12)
    assert np.ndim(got) == 0, f"cross_entropy must return a scalar, got shape {np.shape(got)}"
    np.testing.assert_allclose(m.cross_entropy_grad(np.array([[0.0, 0.0]]), np.array([0])), [[-0.5, 0.5]])


def test_cross_entropy_matches_reference():
    rng = np.random.default_rng(0)
    for N, C in [(5, 3), (1, 7), (16, 2)]:
        z = rng.normal(scale=3.0, size=(N, C))
        y = rng.integers(0, C, size=N)
        np.testing.assert_allclose(m.cross_entropy(z, y), reference_cross_entropy(z, y), rtol=1e-10,
                                   err_msg=f"N={N}, C={C}")


def test_cross_entropy_is_stable():
    got = m.cross_entropy(np.array([[1000.0, 0.0]]), np.array([1]))
    assert np.isfinite(got), f"cross_entropy([[1000, 0]], [1]) = {got}: use x - logsumexp(x), not log(softmax(x))"
    np.testing.assert_allclose(got, 1000.0, rtol=1e-12)
    got = m.cross_entropy(np.array([[1000.0, 1000.0], [-1000.0, -1000.0]]), np.array([0, 1]))
    np.testing.assert_allclose(got, np.log(2.0), rtol=1e-12, err_msg="subtract the row max before exp")
    g = m.cross_entropy_grad(np.array([[1000.0, 0.0]]), np.array([1]))
    assert np.all(np.isfinite(g)), f"gradient at logits [[1000, 0]] is {g}"
    np.testing.assert_allclose(g, [[1.0, -1.0]], atol=1e-12)


def test_gradient_matches_reference():
    rng = np.random.default_rng(1)
    z = rng.normal(size=(6, 4))
    y = rng.integers(0, 4, size=6)
    g = m.cross_entropy_grad(z, y)
    assert g.shape == z.shape, f"gradient shape {g.shape}, expected {z.shape}"
    np.testing.assert_allclose(g, reference_grad(z, y), rtol=1e-10, atol=1e-14,
                               err_msg="expected (softmax(z) - one_hot(y)) / N")
    np.testing.assert_allclose(g.sum(axis=1), 0.0, atol=1e-12, err_msg="each row of the gradient sums to 0")


def test_gradient_finite_differences():
    rng = np.random.default_rng(2)
    z = rng.normal(size=(4, 5))
    y = rng.integers(0, 5, size=4)
    g = m.cross_entropy_grad(z, y)
    h = 1e-5
    num = np.zeros_like(z)
    for idx in np.ndindex(z.shape):
        zp, zm = z.copy(), z.copy()
        zp[idx] += h
        zm[idx] -= h
        num[idx] = (m.cross_entropy(zp, y) - m.cross_entropy(zm, y)) / (2 * h)
    np.testing.assert_allclose(g, num, atol=1e-8, err_msg="analytic gradient disagrees with central differences")
