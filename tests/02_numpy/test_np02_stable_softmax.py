import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference_logsumexp(x, axis):
    x = np.asarray(x, dtype=np.float64)
    return np.log(np.sum(np.exp(x), axis=axis))  # fine for small, moderate values


def test_softmax_example():
    got = m.softmax(np.array([1.0, 2.0, 3.0]))
    np.testing.assert_allclose(got, [0.09003057, 0.24472847, 0.66524096], rtol=1e-6)


def test_softmax_sums_to_one_along_axis():
    x = np.random.default_rng(0).normal(size=(4, 5, 6))
    for axis in (0, 1, 2, -1):
        s = m.softmax(x, axis=axis)
        assert s.shape == x.shape, f"softmax must keep the shape {x.shape}, got {s.shape}"
        np.testing.assert_allclose(s.sum(axis=axis), 1.0, rtol=1e-12)


def test_softmax_no_overflow():
    s = m.softmax(np.array([1000.0, 1000.0]))
    assert np.all(np.isfinite(s)), f"got {s}: did you subtract the max before exp?"
    np.testing.assert_allclose(s, [0.5, 0.5])
    s = m.softmax(np.array([[1000.0, 0.0], [-1000.0, 0.0]]), axis=1)
    np.testing.assert_allclose(s, [[1.0, 0.0], [0.0, 1.0]], atol=1e-12)


def test_log_softmax_keeps_tiny_probabilities():
    got = m.log_softmax(np.array([0.0, -1000.0]))
    assert np.all(np.isfinite(got)), f"got {got}: log(softmax) underflows; use x - logsumexp(x)"
    np.testing.assert_allclose(got, [0.0, -1000.0], atol=1e-9)


def test_logsumexp_matches_reference_and_shapes():
    x = np.random.default_rng(1).normal(size=(3, 4))
    np.testing.assert_allclose(m.logsumexp(x, axis=1), reference_logsumexp(x, 1), rtol=1e-12)
    np.testing.assert_allclose(m.logsumexp(x, axis=0), reference_logsumexp(x, 0), rtol=1e-12)
    assert m.logsumexp(x, axis=1).shape == (3,)
    assert m.logsumexp(x, axis=1, keepdims=True).shape == (3, 1)
    np.testing.assert_allclose(m.logsumexp(np.zeros((2, 3)), axis=1), [np.log(3)] * 2)


def test_logsumexp_large_values():
    got = m.logsumexp(np.array([1000.0, 1000.0]))
    np.testing.assert_allclose(got, 1000.0 + np.log(2.0))


def test_consistency():
    x = np.random.default_rng(2).normal(scale=30, size=(7, 11))
    np.testing.assert_allclose(np.exp(m.log_softmax(x, axis=1)), m.softmax(x, axis=1), rtol=1e-10, atol=1e-300)
