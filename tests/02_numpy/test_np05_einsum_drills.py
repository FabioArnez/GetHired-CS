import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def test_docstring_examples():
    A = np.array([[1.0, 2.0], [3.0, 4.0]])
    np.testing.assert_allclose(m.trace(A), 5.0)
    np.testing.assert_allclose(m.diagonal(A), [1.0, 4.0])
    np.testing.assert_allclose(m.outer(np.array([1.0, 2.0]), np.array([3.0, 4.0, 5.0])), [[3, 4, 5], [6, 8, 10]])
    np.testing.assert_allclose(m.row_sq_norms(np.array([[3.0, 4.0], [1.0, 1.0]])), [25.0, 2.0])
    np.testing.assert_allclose(m.bilinear(np.array([[1.0, 0.0]]), np.eye(2), np.array([[2.0, 3.0]])), [2.0])


def test_batched_matmul_3d_and_4d():
    rng = np.random.default_rng(0)
    A, B = rng.normal(size=(5, 3, 4)), rng.normal(size=(5, 4, 2))
    got = m.batched_matmul(A, B)
    assert got.shape == (5, 3, 2), f"(5, 3, 4) x (5, 4, 2) should give (5, 3, 2), got {got.shape}"
    np.testing.assert_allclose(got, A @ B, rtol=1e-12, atol=1e-12)
    A, B = rng.normal(size=(2, 3, 4, 5)), rng.normal(size=(2, 3, 5, 6))
    got = m.batched_matmul(A, B)
    assert got.shape == (2, 3, 4, 6), f"4-D inputs: expected (2, 3, 4, 6), got {got.shape}; use '...' for batch dims"
    np.testing.assert_allclose(got, A @ B, rtol=1e-12, atol=1e-12)
    A, B = rng.normal(size=(3, 4)), rng.normal(size=(4, 7))  # no batch dims at all
    np.testing.assert_allclose(m.batched_matmul(A, B), A @ B, rtol=1e-12, atol=1e-12)


def test_trace_and_diagonal():
    A = np.random.default_rng(1).normal(size=(6, 6))
    np.testing.assert_allclose(m.trace(A), np.trace(A), rtol=1e-12)
    assert np.ndim(m.trace(A)) == 0, "trace must return a scalar"
    np.testing.assert_allclose(m.diagonal(A), np.diag(A))


def test_outer():
    rng = np.random.default_rng(2)
    u, v = rng.normal(size=4), rng.normal(size=7)
    got = m.outer(u, v)
    assert got.shape == (4, 7), f"outer of (4,) and (7,) should be (4, 7), got {got.shape}"
    np.testing.assert_allclose(got, np.outer(u, v), rtol=1e-12)


def test_bilinear():
    rng = np.random.default_rng(3)
    x, A, y = rng.normal(size=(6, 3)), rng.normal(size=(3, 5)), rng.normal(size=(6, 5))
    got = m.bilinear(x, A, y)
    assert got.shape == (6,), f"bilinear should return one number per batch row (6,), got {got.shape}"
    want = np.array([x[b] @ A @ y[b] for b in range(6)])
    np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-12)


def test_attention_scores():
    rng = np.random.default_rng(4)
    q, k = rng.normal(size=(2, 3, 4, 8)), rng.normal(size=(2, 3, 6, 8))
    got = m.attention_scores(q, k)
    assert got.shape == (2, 3, 4, 6), f"expected (B, H, T, S) = (2, 3, 4, 6), got {got.shape}"
    np.testing.assert_allclose(got, q @ k.swapaxes(-1, -2), rtol=1e-12, atol=1e-12,
                               err_msg="scores[b, h, t, s] = <q[b, h, t], k[b, h, s]>, without scaling")


def test_row_sq_norms():
    X = np.random.default_rng(5).normal(size=(9, 4))
    got = m.row_sq_norms(X)
    assert got.shape == (9,), f"expected one value per row (9,), got {got.shape}"
    np.testing.assert_allclose(got, (X**2).sum(axis=1), rtol=1e-12)
