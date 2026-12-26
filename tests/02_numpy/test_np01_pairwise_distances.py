import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def loop_sq_euclidean(A, B):
    out = np.zeros((len(A), len(B)))
    for i in range(len(A)):
        for j in range(len(B)):
            out[i, j] = np.sum((A[i] - B[j]) ** 2)
    return out


def loop_cosine(A, B):
    out = np.zeros((len(A), len(B)))
    for i in range(len(A)):
        for j in range(len(B)):
            na, nb = np.linalg.norm(A[i]), np.linalg.norm(B[j])
            out[i, j] = 0.0 if na == 0 or nb == 0 else A[i] @ B[j] / (na * nb)
    return out


def test_docstring_examples():
    A = np.array([[0.0, 0.0], [1.0, 1.0]])
    B = np.array([[1.0, 0.0], [0.0, 0.0], [3.0, 4.0]])
    np.testing.assert_allclose(m.sq_euclidean(A, B), [[1, 0, 25], [1, 2, 13]], atol=1e-12)
    np.testing.assert_allclose(m.euclidean(A, B), [[1, 0, 5], [1, np.sqrt(2), np.sqrt(13)]], atol=1e-12)
    got = m.cosine_similarity(np.array([[1.0, 0.0], [0.0, 0.0]]), np.array([[1.0, 1.0], [0.0, 2.0]]))
    np.testing.assert_allclose(got, [[np.sqrt(0.5), 0.0], [0.0, 0.0]], atol=1e-12)


def test_matches_double_loop():
    rng = np.random.default_rng(0)
    for n, mm, d in [(7, 5, 3), (1, 4, 1), (6, 1, 10), (9, 9, 2)]:
        A, B = rng.normal(size=(n, d)), rng.normal(size=(mm, d))
        want = loop_sq_euclidean(A, B)
        got = m.sq_euclidean(A, B)
        assert got.shape == (n, mm), f"sq_euclidean on A {A.shape}, B {B.shape}: shape {got.shape}, expected {(n, mm)}"
        np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-10, err_msg=f"sq_euclidean, n={n} m={mm} d={d}")
        np.testing.assert_allclose(m.euclidean(A, B), np.sqrt(want), rtol=1e-10, atol=1e-8,
                                   err_msg=f"euclidean, n={n} m={mm} d={d}")
        np.testing.assert_allclose(m.cosine_similarity(A, B), loop_cosine(A, B), rtol=1e-10, atol=1e-12,
                                   err_msg=f"cosine_similarity, n={n} m={mm} d={d}")


def test_symmetry():
    rng = np.random.default_rng(1)
    A, B = rng.normal(size=(4, 3)), rng.normal(size=(6, 3))
    np.testing.assert_allclose(m.sq_euclidean(A, B), m.sq_euclidean(B, A).T, atol=1e-12)


def test_no_negative_values_or_nan_with_large_offset():
    # Points far from the origin: ||a||^2 ~ 5e6 while distances are ~ 1, so the expansion
    # suffers from cancellation. The reference formula gives values like -2e-9 before clipping.
    X = np.random.default_rng(0).normal(size=(30, 5)) + 1e3
    D2 = m.sq_euclidean(X, X)
    assert np.all(D2 >= 0), f"sq_euclidean has negative entries (min {D2.min():.3g}): clip with np.maximum(D2, 0)"
    D = m.euclidean(X, X)
    assert not np.any(np.isnan(D)), "euclidean(X, X) contains nan: sqrt of a tiny negative number, clip first"
    np.testing.assert_allclose(D2, loop_sq_euclidean(X, X), atol=1e-5)


def test_self_distances_are_zero():
    X = np.random.default_rng(2).normal(size=(8, 4))
    np.testing.assert_allclose(np.diag(m.euclidean(X, X)), 0.0, atol=1e-6)
    np.testing.assert_allclose(np.diag(m.cosine_similarity(X, X)), 1.0, rtol=1e-12)


def test_cosine_properties():
    rng = np.random.default_rng(3)
    A, B = rng.normal(size=(5, 4)), rng.normal(size=(3, 4))
    S = m.cosine_similarity(A, B)
    assert np.all(np.abs(S) <= 1 + 1e-12), "cosine similarity must lie in [-1, 1]"
    # invariant to positive rescaling of each point
    scaled = m.cosine_similarity(A * rng.uniform(0.1, 10, size=(5, 1)), B * 7.0)
    np.testing.assert_allclose(scaled, S, rtol=1e-10, atol=1e-12)


def test_cosine_zero_vector_gives_zero_not_nan():
    A = np.array([[0.0, 0.0, 0.0], [1.0, 2.0, 2.0]])
    B = np.array([[3.0, 0.0, 4.0], [0.0, 0.0, 0.0]])
    S = m.cosine_similarity(A, B)
    assert np.all(np.isfinite(S)), f"got {S}: divide by max(norm, 1e-12), not by the raw norm"
    np.testing.assert_allclose(S, [[0.0, 0.0], [11.0 / 15.0, 0.0]], atol=1e-12)
