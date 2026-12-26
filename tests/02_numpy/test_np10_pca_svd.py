import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

SCALES = np.array([5.0, 2.0, 1.0, 0.3])  # distinct variances: the directions are well defined


def make_data(seed, N=200):
    rng = np.random.default_rng(seed)
    R, _ = np.linalg.qr(rng.normal(size=(4, 4)))  # random rotation
    return rng.normal(size=(N, 4)) * SCALES @ R.T + np.array([10.0, -3.0, 2.0, 7.0])


def reference_eig(X):
    """Eigenvalues (descending) and eigenvectors (as rows) of the sample covariance."""
    vals, vecs = np.linalg.eigh(np.cov(X, rowvar=False))
    order = np.argsort(vals)[::-1]
    return vals[order], vecs[:, order].T


def test_docstring_example():
    X = np.array([[2.0, 0.0], [0.0, 1.0], [-2.0, 0.0], [0.0, -1.0]])
    p = m.PCA(2).fit(X)
    assert isinstance(p, m.PCA), "fit must return self"
    np.testing.assert_allclose(p.mean_, [0.0, 0.0], atol=1e-12)
    np.testing.assert_allclose(np.abs(p.components_), [[1.0, 0.0], [0.0, 1.0]], atol=1e-12)
    np.testing.assert_allclose(p.explained_variance_, [8 / 3, 2 / 3], rtol=1e-12)
    np.testing.assert_allclose(p.explained_variance_ratio_, [0.8, 0.2], rtol=1e-12)
    np.testing.assert_allclose(m.effective_rank(np.diag([3.0, 3.0, 0.0])), 2.0, rtol=1e-12)


def test_fit_matches_covariance_eigendecomposition():
    X = make_data(0)
    vals, vecs = reference_eig(X)
    p = m.PCA(3).fit(X)
    np.testing.assert_allclose(p.mean_, X.mean(axis=0), rtol=1e-12)
    assert p.components_.shape == (3, 4), f"components_ should be (k, d) = (3, 4), got {p.components_.shape}"
    np.testing.assert_allclose(p.components_ @ p.components_.T, np.eye(3), atol=1e-10,
                               err_msg="components_ rows must be orthonormal")
    np.testing.assert_allclose(p.explained_variance_, vals[:3], rtol=1e-10,
                               err_msg="explained_variance_ = s**2 / (N - 1), sorted descending")
    # sign ambiguity: v and -v are both valid, so compare |<v, v_ref>| with 1
    overlap = np.abs(np.sum(p.components_ * vecs[:3], axis=1))
    np.testing.assert_allclose(overlap, 1.0, atol=1e-8, err_msg="components must match the covariance eigenvectors (up to sign)")
    Xc = X - X.mean(axis=0)
    np.testing.assert_allclose(p.singular_values_, np.linalg.svd(Xc, compute_uv=False)[:3], rtol=1e-10)


def test_explained_variance_ratio_uses_all_directions():
    X = make_data(1)
    vals, _ = reference_eig(X)
    p = m.PCA(2).fit(X)
    np.testing.assert_allclose(p.explained_variance_ratio_, vals[:2] / vals.sum(), rtol=1e-10,
                               err_msg="divide by the total variance over ALL d directions")
    assert p.explained_variance_ratio_.sum() < 1.0
    np.testing.assert_allclose(m.PCA(4).fit(X).explained_variance_ratio_.sum(), 1.0, rtol=1e-12)


def test_transform_projects_centered_data():
    X = make_data(2)
    p = m.PCA(3).fit(X)
    Z = p.transform(X)
    assert Z.shape == (200, 3), f"transform should return (N, k) = (200, 3), got {Z.shape}"
    np.testing.assert_allclose(Z, (X - X.mean(axis=0)) @ p.components_.T, rtol=1e-10, atol=1e-10)
    cov = np.cov(Z, rowvar=False)  # the scores are uncorrelated, with the explained variances
    np.testing.assert_allclose(cov, np.diag(p.explained_variance_), atol=1e-8)
    X_new = np.random.default_rng(3).normal(size=(5, 4))  # new points use the TRAINING mean
    np.testing.assert_allclose(p.transform(X_new), (X_new - X.mean(axis=0)) @ p.components_.T, rtol=1e-10, atol=1e-10)


def test_inverse_transform_and_reconstruction_error():
    X = make_data(4)
    p = m.PCA(4).fit(X)
    np.testing.assert_allclose(p.inverse_transform(p.transform(X)), X, atol=1e-10,
                               err_msg="with k = d the round trip must be exact")
    vals, _ = reference_eig(X)
    p2 = m.PCA(2).fit(X)
    X_hat = p2.inverse_transform(p2.transform(X))
    assert X_hat.shape == X.shape
    err = np.sum((X - X_hat) ** 2)
    np.testing.assert_allclose(err, (len(X) - 1) * vals[2:].sum(), rtol=1e-8,
                               err_msg="rank-k reconstruction error = (N - 1) * sum of discarded eigenvalues")


def test_whitening():
    X = make_data(5)
    p = m.PCA(3, whiten=True).fit(X)
    Z = p.transform(X)
    np.testing.assert_allclose(np.cov(Z, rowvar=False), np.eye(3), atol=1e-8,
                               err_msg="whitened scores must have identity covariance (ddof = 1)")
    pw = m.PCA(4, whiten=True).fit(X)
    np.testing.assert_allclose(pw.inverse_transform(pw.transform(X)), X, atol=1e-9,
                               err_msg="inverse_transform must undo the whitening scale")
    p_plain = m.PCA(3).fit(X)
    np.testing.assert_allclose(np.abs(Z), np.abs(p_plain.transform(X)) / np.sqrt(p_plain.explained_variance_),
                               rtol=1e-8, atol=1e-10)


def test_effective_rank():
    rng = np.random.default_rng(6)
    U, _ = np.linalg.qr(rng.normal(size=(10, 4)))
    V, _ = np.linalg.qr(rng.normal(size=(6, 4)))
    s = np.array([4.0, 2.0, 1.0, 1.0])
    X = U @ np.diag(s) @ V.T
    p = s / s.sum()
    np.testing.assert_allclose(m.effective_rank(X), np.exp(-(p * np.log(p)).sum()), rtol=1e-10)
    np.testing.assert_allclose(m.effective_rank(7.0 * X), m.effective_rank(X), rtol=1e-10,
                               err_msg="effective rank is scale invariant")
    np.testing.assert_allclose(m.effective_rank(U[:, :3] @ V[:, :3].T), 3.0, rtol=1e-10,
                               err_msg="3 equal non-zero singular values -> effective rank 3")
    np.testing.assert_allclose(m.effective_rank(np.outer(rng.normal(size=8), rng.normal(size=5))), 1.0, rtol=1e-8,
                               err_msg="rank-1 matrix -> effective rank 1")


def test_effective_rank_does_not_center():
    # all-ones matrix: rank 1 as given (centering it would give the zero matrix and a nan)
    got = m.effective_rank(np.ones((10, 3)))
    assert np.isfinite(got), f"effective_rank(ones) = {got}: use the singular values of X as given, no centering"
    np.testing.assert_allclose(got, 1.0, rtol=1e-8)
