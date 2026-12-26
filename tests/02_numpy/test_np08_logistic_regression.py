import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def blobs(seed, n=100, sep=2.5):
    """Two Gaussian blobs in 2-D, labels 0 / 1, (almost) linearly separable."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.5).astype(float)
    X = rng.normal(size=(n, 2)) + np.where(y[:, None] == 1, sep, -sep) * np.array([1.0, 0.5])
    return X, y


def naive_bce(w, b, X, y, l2):
    p = 1.0 / (1.0 + np.exp(-(X @ w + b)))
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + 0.5 * l2 * w @ w


def test_sigmoid_values():
    got = m.sigmoid(np.array([0.0, 1000.0, -1000.0]))
    np.testing.assert_allclose(got, [0.5, 1.0, 0.0], atol=1e-300)
    z = np.linspace(-30, 30, 61)
    np.testing.assert_allclose(m.sigmoid(z), 1.0 / (1.0 + np.exp(-z)), rtol=1e-12)
    np.testing.assert_allclose(m.sigmoid(-z), 1.0 - m.sigmoid(z), atol=1e-15, err_msg="sigmoid(-z) = 1 - sigmoid(z)")
    Z = np.array([[0.0, 2.0], [-2.0, 5.0]])
    assert m.sigmoid(Z).shape == (2, 2), "sigmoid must keep the input shape"


def test_sigmoid_does_not_overflow():
    z = np.array([-1000.0, -800.0, -50.0, 0.0, 50.0, 800.0, 1000.0])
    with np.errstate(over="raise", invalid="raise"):
        try:
            got = m.sigmoid(z)
        except FloatingPointError as exc:
            raise AssertionError(
                f"sigmoid overflowed ({exc}). exp(-z) overflows for z = -1000; note that np.where "
                "evaluates both branches. Use e = exp(-|z|)."
            ) from None
    assert np.all((got >= 0) & (got <= 1)), f"sigmoid values must be in [0, 1], got {got}"


def test_loss_examples():
    got = m.logistic_loss(np.zeros(2), 0.0, np.ones((3, 2)), np.array([0.0, 1.0, 1.0]))
    np.testing.assert_allclose(got, np.log(2.0), rtol=1e-12)
    got = m.logistic_loss(np.array([1000.0]), 0.0, np.array([[1.0], [-1.0]]), np.array([0.0, 1.0]))
    assert np.isfinite(got), f"loss = {got}: compute it from the logits, log(1 + exp(z)) - y z, not from log(p)"
    np.testing.assert_allclose(got, 1000.0, rtol=1e-12)


def test_loss_matches_naive_for_moderate_logits():
    X, y = blobs(0, n=30, sep=0.5)
    rng = np.random.default_rng(1)
    w, b = rng.normal(size=2), 0.3
    for l2 in (0.0, 0.7):
        np.testing.assert_allclose(m.logistic_loss(w, b, X, y, l2), naive_bce(w, b, X, y, l2), rtol=1e-10,
                                   err_msg=f"l2={l2}: L = mean BCE + (l2 / 2) ||w||^2, bias not penalised")
    # the bias is not regularised: changing b only changes the data term
    np.testing.assert_allclose(m.logistic_loss(w, 5.0, X, y, 0.7) - m.logistic_loss(w, 5.0, X, y, 0.0),
                               0.35 * w @ w, rtol=1e-10)


def test_gradient_finite_differences():
    X, y = blobs(2, n=25, sep=0.5)
    rng = np.random.default_rng(3)
    w, b, l2 = rng.normal(size=2), -0.4, 0.3
    gw, gb = m.logistic_grad(w, b, X, y, l2)
    assert np.shape(gw) == (2,), f"grad_w should have shape (D,) = (2,), got {np.shape(gw)}"
    assert np.ndim(gb) == 0, f"grad_b should be a scalar, got shape {np.shape(gb)}"
    h = 1e-6
    num_w = np.zeros(2)
    for j in range(2):
        e = np.zeros(2)
        e[j] = h
        num_w[j] = (m.logistic_loss(w + e, b, X, y, l2) - m.logistic_loss(w - e, b, X, y, l2)) / (2 * h)
    num_b = (m.logistic_loss(w, b + h, X, y, l2) - m.logistic_loss(w, b - h, X, y, l2)) / (2 * h)
    np.testing.assert_allclose(gw, num_w, atol=1e-7, err_msg="grad_w disagrees with central differences")
    np.testing.assert_allclose(gb, num_b, atol=1e-7, err_msg="grad_b disagrees with central differences")


def test_gradient_matches_formula():
    X, y = blobs(4, n=20)
    w, b = np.array([0.5, -1.0]), 0.2
    p = 1.0 / (1.0 + np.exp(-(X @ w + b)))
    gw, gb = m.logistic_grad(w, b, X, y, l2=0.1)
    np.testing.assert_allclose(gw, X.T @ (p - y) / len(y) + 0.1 * w, rtol=1e-10)
    np.testing.assert_allclose(gb, np.mean(p - y), rtol=1e-10, atol=1e-14)


def test_training_reaches_high_accuracy():
    X, y = blobs(5, n=120)
    w, b = m.fit_logistic(X, y, lr=0.5, n_steps=200)
    p = m.predict_proba(X, w, b)
    assert p.shape == (120,), f"predict_proba should return (N,), got {p.shape}"
    assert np.all((p > 0) & (p < 1)), "probabilities must be in (0, 1)"
    acc = np.mean((p > 0.5) == (y == 1))
    assert acc >= 0.95, f"training accuracy {acc:.3f} on nearly separable blobs, expected >= 0.95"
    start = m.logistic_loss(np.zeros(2), 0.0, X, y)
    end = m.logistic_loss(w, b, X, y)
    assert end < 0.5 * start, f"loss went from {start:.4f} to only {end:.4f}"


def test_l2_shrinks_weights():
    X, y = blobs(6, n=80)
    w0, _ = m.fit_logistic(X, y, lr=0.5, n_steps=200, l2=0.0)
    w1, _ = m.fit_logistic(X, y, lr=0.5, n_steps=200, l2=0.1)
    assert np.linalg.norm(w1) < 0.8 * np.linalg.norm(w0), (
        f"||w|| with l2=0.1 is {np.linalg.norm(w1):.3f}, without {np.linalg.norm(w0):.3f}: l2 should shrink w"
    )
    # at the optimum of the regularised loss the gradient vanishes
    w, b = m.fit_logistic(X, y, lr=0.5, n_steps=300, l2=0.1)
    gw, gb = m.logistic_grad(w, b, X, y, 0.1)
    assert np.linalg.norm(gw) + abs(gb) < 1e-3, "with l2 > 0 the loss is strongly convex: GD should reach grad ~ 0"
