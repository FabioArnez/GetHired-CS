import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

X_EX = np.array([[0.0], [1.0], [2.0]])
Y_EX = np.array([1.0, 3.0, 5.0])


def with_bias(X):
    return np.hstack([X, np.ones((len(X), 1))])


def reference_ridge(X, y, lam):
    """Ridge on [X, 1] with the bias left out of the penalty: (A^T A + lam P) theta = A^T y."""
    A = with_bias(X)
    P = np.eye(A.shape[1])
    P[-1, -1] = 0.0
    theta = np.linalg.solve(A.T @ A + lam * P, A.T @ y)
    return theta[:-1], theta[-1]


def make_data(seed, N=60, D=3, noise=0.1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(N, D))
    w, b = rng.normal(size=D), rng.normal()
    return X, X @ w + b + noise * rng.normal(size=N), w, b


def test_docstring_examples():
    w, b = m.fit_ols(X_EX, Y_EX)
    np.testing.assert_allclose(w, [2.0], atol=1e-10)
    np.testing.assert_allclose(b, 1.0, atol=1e-10)
    w, b = m.fit_ridge(X_EX, Y_EX, lam=2.0)
    np.testing.assert_allclose(w, [1.0], atol=1e-10)
    np.testing.assert_allclose(b, 2.0, atol=1e-10)
    w, b, losses = m.fit_gd(X_EX, Y_EX, lr=0.1, n_steps=500)
    np.testing.assert_allclose(losses[0], 35.0 / 6.0, rtol=1e-12, err_msg="losses[0] = mean(y**2) / 2 at w = 0, b = 0")
    np.testing.assert_allclose(w, [2.0], atol=1e-3)
    np.testing.assert_allclose(b, 1.0, atol=1e-3)


def test_ols_recovers_noiseless_weights():
    X, y, w_true, b_true = make_data(0, noise=0.0)
    w, b = m.fit_ols(X, y)
    assert np.shape(w) == (3,), f"w should have shape (D,) = (3,), got {np.shape(w)}"
    assert np.ndim(b) == 0, f"b should be a scalar, got shape {np.shape(b)}"
    np.testing.assert_allclose(w, w_true, atol=1e-10)
    np.testing.assert_allclose(b, b_true, atol=1e-10)


def test_ols_matches_lstsq_with_noise():
    X, y, _, _ = make_data(1, noise=0.5)
    theta = np.linalg.lstsq(with_bias(X), y, rcond=None)[0]
    w, b = m.fit_ols(X, y)
    np.testing.assert_allclose(w, theta[:-1], rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(b, theta[-1], rtol=1e-8, atol=1e-10)


def test_ols_rank_deficient_features():
    # Column 2 duplicates column 0: X^T X is singular, so inv / solve on it fails or returns
    # garbage. Any least-squares minimizer is accepted: check predictions and normal equations.
    X, y, _, _ = make_data(2, D=2, noise=0.3)
    X = np.hstack([X, X[:, :1]])
    w, b = m.fit_ols(X, y)
    assert np.all(np.isfinite(w)), f"weights {w} are not finite: use np.linalg.lstsq, not inv/solve"
    A = with_bias(X)
    want_pred = A @ np.linalg.lstsq(A, y, rcond=None)[0]
    np.testing.assert_allclose(X @ w + b, want_pred, rtol=1e-8, atol=1e-8)
    r = X @ w + b - y
    np.testing.assert_allclose(A.T @ r, 0.0, atol=1e-8, err_msg="normal equations A^T (A theta - y) = 0 violated")


def test_ridge_matches_reference():
    X, y, _, _ = make_data(3, noise=0.5)
    y = y + 5.0  # non-zero mean: penalizing the bias would now visibly change the answer
    for lam in (0.1, 1.0, 30.0):
        w, b = m.fit_ridge(X, y, lam)
        w_ref, b_ref = reference_ridge(X, y, lam)
        np.testing.assert_allclose(w, w_ref, rtol=1e-8, atol=1e-10, err_msg=f"lam={lam}: w")
        np.testing.assert_allclose(b, b_ref, rtol=1e-8, atol=1e-10, err_msg=f"lam={lam}: b (is the bias penalized?)")


def test_ridge_limits():
    X, y, _, _ = make_data(4, noise=0.5)
    y = y + 5.0
    w, b = m.fit_ridge(X, y, 1e8)  # huge penalty: w -> 0, but the (unpenalized) bias -> mean(y)
    np.testing.assert_allclose(w, 0.0, atol=1e-5)
    np.testing.assert_allclose(b, y.mean(), atol=1e-5, err_msg="with huge lam the bias must tend to mean(y), not 0")
    w, b = m.fit_ridge(X, y, 1e-10)  # tiny penalty: same as OLS
    w_ols, b_ols = m.fit_ols(X, y)
    np.testing.assert_allclose(w, w_ols, atol=1e-7)
    np.testing.assert_allclose(b, b_ols, atol=1e-7)


def test_ridge_with_duplicate_column_splits_weight():
    X, y, _, _ = make_data(5, D=2, noise=0.3)
    X = np.hstack([X, X[:, :1]])  # singular X^T X, but X^T X + lam I is fine
    w, b = m.fit_ridge(X, y, 1.0)
    w_ref, b_ref = reference_ridge(X, y, 1.0)
    np.testing.assert_allclose(w, w_ref, rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(w[0], w[2], rtol=1e-8, err_msg="ridge shares weight equally between identical columns")


def test_gd_converges_to_closed_form():
    X, y, _, _ = make_data(6, N=100, noise=0.2)
    w, b, losses = m.fit_gd(X, y, lr=0.5, n_steps=300)
    assert len(losses) == 300, f"losses should have one entry per step (300), got {len(losses)}"
    np.testing.assert_allclose(losses[0], 0.5 * np.mean(y**2), rtol=1e-12,
                               err_msg="losses[0] is L(w=0, b=0) = mean(y**2) / 2 (note the 1/2)")
    assert np.all(np.diff(losses) <= 1e-12), "the loss must not increase with this small learning rate"
    w_ols, b_ols = m.fit_ols(X, y)
    np.testing.assert_allclose(w, w_ols, atol=1e-8, err_msg="GD should converge to the OLS solution")
    np.testing.assert_allclose(b, b_ols, atol=1e-8)


def test_gd_final_loss_matches_ols_loss():
    X, y, _, _ = make_data(7, N=80, noise=1.0)
    w, b, losses = m.fit_gd(X, y, lr=0.3, n_steps=300)
    w_ols, b_ols = m.fit_ols(X, y)
    ols_loss = 0.5 * np.mean((X @ w_ols + b_ols - y) ** 2)
    np.testing.assert_allclose(losses[-1], ols_loss, rtol=1e-6)
