import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def test_docstring_example():
    x = np.array([1.0, -2.0, 3.0])
    got = m.numerical_gradient(lambda v: np.sum(v**2), x)
    np.testing.assert_allclose(got, [2.0, -4.0, 6.0], rtol=1e-8)


def test_any_shape():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(3, 4, 2))
    W = rng.normal(size=(3, 4, 2))
    got = m.numerical_gradient(lambda v: np.sum(np.sin(v) * W), x)
    assert got.shape == x.shape, f"gradient shape {got.shape}, expected {x.shape}"
    np.testing.assert_allclose(got, np.cos(x) * W, rtol=1e-6, atol=1e-8)


def test_uses_central_differences_with_the_given_eps():
    # For f = sum(x^3) the central difference is exactly 3 x^2 + eps^2
    # (a forward difference would give 3 x^2 + 3 x eps + eps^2).
    x = np.array([0.5, -1.0, 2.0])
    got = m.numerical_gradient(lambda v: np.sum(v**3), x, eps=0.5)
    np.testing.assert_allclose(got, 3 * x**2 + 0.25, rtol=1e-12,
                               err_msg="expected (f(x+eps) - f(x-eps)) / (2 eps) with the eps argument")
    got = m.numerical_gradient(lambda v: np.sum(v**3), x, eps=1e-4)
    np.testing.assert_allclose(got, 3 * x**2, atol=1e-6)


def test_function_that_reads_x_through_a_closure():
    rng = np.random.default_rng(1)
    params = {"W": rng.normal(size=(3, 2))}
    A = rng.normal(size=(4, 3))

    def loss(_ignored):  # reads the weights from the dict, like a real model would
        return 0.5 * np.sum((A @ params["W"]) ** 2)

    got = m.numerical_gradient(loss, params["W"])
    want = A.T @ (A @ params["W"])
    np.testing.assert_allclose(got, want, rtol=1e-6, atol=1e-8,
                               err_msg="perturb x in place: f may ignore its argument and read x via a closure")


def test_x_is_restored_exactly():
    x = np.random.default_rng(2).normal(size=(5, 4)) * 1e3
    before = x.copy()
    m.numerical_gradient(lambda v: np.sum(np.tanh(v)), x, eps=1e-5)
    assert x.dtype == before.dtype
    assert np.array_equal(x, before), (
        "x changed during the gradient check: save each entry and assign it back "
        "(adding and then subtracting eps is not exact in floating point)"
    )


def test_relative_error_examples():
    got = m.relative_error(np.array([1.0, 0.0]), np.array([1.1, 0.0]))
    assert abs(got - 0.1 / 2.1) < 1e-12, f"relative_error([1, 0], [1.1, 0]) = {got}, expected {0.1 / 2.1}"
    assert m.relative_error(np.zeros(3), np.zeros(3)) == 0.0, "both zero must give 0.0, not nan"
    x = np.random.default_rng(3).normal(size=(4, 5))
    assert m.relative_error(x, x.copy()) == 0.0


def test_relative_error_is_the_max_over_entries_and_scale_free():
    a = np.ones((3, 4))
    b = a.copy()
    b[2, 1] = 3.0  # one bad entry: |1 - 3| / (1 + 3) = 0.5
    assert abs(m.relative_error(a, b) - 0.5) < 1e-12, "expected the max over entries (0.5)"
    assert abs(m.relative_error(b, a) - 0.5) < 1e-12, "relative_error must be symmetric"
    assert abs(m.relative_error(1e-8 * a, 1e-8 * b) - 0.5) < 1e-12, "relative error must not depend on the scale"


def _softmax_regression(seed=4, N=8, D=3, C=4):
    rng = np.random.default_rng(seed)
    X, W = rng.normal(size=(N, D)), rng.normal(size=(D, C))
    y = rng.integers(0, C, size=N)

    def loss(_):
        z = X @ W
        z = z - z.max(axis=1, keepdims=True)
        logp = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
        return -logp[np.arange(N), y].mean()

    z = X @ W
    p = np.exp(z - z.max(axis=1, keepdims=True))
    p /= p.sum(axis=1, keepdims=True)
    onehot = np.eye(C)[y]
    correct = X.T @ (p - onehot) / N
    return W, loss, correct, X, p, onehot


def test_accepts_the_correct_analytic_gradient():
    W, loss, correct, *_ = _softmax_regression()
    num = m.numerical_gradient(loss, W)
    err = m.relative_error(num, correct)
    assert err < 1e-7, f"relative error {err:.2e} between numerical and correct analytic gradient, expected < 1e-7"


def test_catches_wrong_analytic_gradients():
    W, loss, correct, X, p, onehot = _softmax_regression()
    num = m.numerical_gradient(loss, W)
    wrong = {
        "forgot the 1/N": X.T @ (p - onehot),
        "sign error": -correct,
        "diagonal entries off by 0.05": correct + np.eye(*correct.shape) * 0.05,
    }
    for name, g in wrong.items():
        err = m.relative_error(num, g)
        assert err > 1e-2, f"gradient with bug '{name}' passed the check (relative error {err:.2e})"
