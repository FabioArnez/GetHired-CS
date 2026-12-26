import numpy as np
import torch

from gymlib.loader import load_for

m = load_for(__file__)


def make_pair(D, seed=0, momentum=0.1, eps=1e-5):
    """Our layer and a torch.nn.BatchNorm1d with the same (random) gamma and beta."""
    rng = np.random.default_rng(seed)
    ours = m.BatchNorm1d(D, momentum=momentum, eps=eps)
    ours.gamma = rng.normal(size=D)
    ours.beta = rng.normal(size=D)
    ref = torch.nn.BatchNorm1d(D, eps=eps, momentum=momentum, dtype=torch.float64)
    with torch.no_grad():
        ref.weight.copy_(torch.from_numpy(ours.gamma))
        ref.bias.copy_(torch.from_numpy(ours.beta))
    return ours, ref


def test_docstring_example():
    bn = m.BatchNorm1d(2)
    out = bn.forward(np.array([[1.0, 10.0], [3.0, 30.0]]))
    np.testing.assert_allclose(out, [[-1.0, -1.0], [1.0, 1.0]], atol=1e-4)
    np.testing.assert_allclose(bn.running_mean, [0.2, 2.0], rtol=1e-12)
    np.testing.assert_allclose(bn.running_var, [1.1, 20.9], rtol=1e-12,
                               err_msg="running_var must use the UNBIASED batch variance (divide by N - 1)")


def test_training_output_is_normalized_per_feature():
    x = np.random.default_rng(1).normal(loc=5.0, scale=3.0, size=(64, 4))
    out = m.BatchNorm1d(4).forward(x)
    assert out.shape == x.shape
    np.testing.assert_allclose(out.mean(axis=0), 0.0, atol=1e-10, err_msg="per-feature batch mean should be 0")
    np.testing.assert_allclose(out.std(axis=0), 1.0, atol=1e-5, err_msg="per-feature (biased) std should be ~1")


def test_matches_torch_in_training_mode_and_running_stats():
    rng = np.random.default_rng(2)
    ours, ref = make_pair(5, seed=2)
    for step in range(3):
        x = rng.normal(loc=1.0, scale=2.0, size=(8, 5))
        got = ours.forward(x)
        want = ref(torch.from_numpy(x)).detach().numpy()
        np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-12, err_msg=f"training forward, step {step}")
    np.testing.assert_allclose(ours.running_mean, ref.running_mean.numpy(), rtol=1e-10, err_msg="running_mean")
    np.testing.assert_allclose(ours.running_var, ref.running_var.numpy(), rtol=1e-10, err_msg="running_var")


def test_momentum_argument_is_used():
    rng = np.random.default_rng(3)
    ours, ref = make_pair(3, seed=3, momentum=0.5)
    for _ in range(2):
        x = rng.normal(size=(6, 3))
        ours.forward(x)
        ref(torch.from_numpy(x))
    np.testing.assert_allclose(ours.running_mean, ref.running_mean.numpy(), rtol=1e-10)
    np.testing.assert_allclose(ours.running_var, ref.running_var.numpy(), rtol=1e-10)


def test_eval_mode_uses_running_stats_and_does_not_update_them():
    rng = np.random.default_rng(4)
    ours, ref = make_pair(4, seed=4)
    for _ in range(3):
        x = rng.normal(loc=-2.0, scale=0.5, size=(10, 4))
        ours.forward(x)
        ref(torch.from_numpy(x))
    ours.training = False
    ref.eval()
    rm, rv = ours.running_mean.copy(), ours.running_var.copy()
    x = rng.normal(size=(3, 4))
    got = ours.forward(x)
    want = ref(torch.from_numpy(x)).detach().numpy()
    np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-12, err_msg="eval mode must use the running statistics")
    np.testing.assert_array_equal(ours.running_mean, rm, err_msg="eval mode must not update running_mean")
    np.testing.assert_array_equal(ours.running_var, rv, err_msg="eval mode must not update running_var")
    one = ours.forward(x[:1])  # a single sample is fine in eval mode
    np.testing.assert_allclose(one, want[:1], rtol=1e-10, atol=1e-12)


def test_constant_feature_does_not_give_nan():
    x = np.random.default_rng(5).normal(size=(6, 3))
    x[:, 1] = 7.0  # zero batch variance
    bn = m.BatchNorm1d(3)
    bn.beta = np.array([0.0, 0.5, 0.0])
    out = bn.forward(x)
    assert np.all(np.isfinite(out)), "zero-variance feature gave inf/nan: add eps inside the sqrt"
    np.testing.assert_allclose(out[:, 1], 0.5, atol=1e-12)


def test_backward_matches_torch_autograd():
    rng = np.random.default_rng(6)
    for N, D in [(4, 3), (16, 5)]:
        ours, ref = make_pair(D, seed=N)
        x = rng.normal(loc=0.5, scale=1.5, size=(N, D))
        dout = rng.normal(size=(N, D))
        ours.forward(x)
        dx, dgamma, dbeta = ours.backward(dout)
        xt = torch.tensor(x, requires_grad=True)
        (ref(xt) * torch.from_numpy(dout)).sum().backward()
        assert dx.shape == (N, D) and dgamma.shape == (D,) and dbeta.shape == (D,), "wrong gradient shapes"
        np.testing.assert_allclose(dx, xt.grad.numpy(), rtol=1e-8, atol=1e-10, err_msg=f"dx, N={N}")
        np.testing.assert_allclose(dgamma, ref.weight.grad.numpy(), rtol=1e-8, atol=1e-10, err_msg="dgamma")
        np.testing.assert_allclose(dbeta, ref.bias.grad.numpy(), rtol=1e-8, atol=1e-10, err_msg="dbeta")


def numeric_grad(f, x, eps=1e-6):
    g = np.zeros_like(x)
    for idx in np.ndindex(x.shape):
        old = x[idx]
        x[idx] = old + eps
        fp = f()
        x[idx] = old - eps
        fm = f()
        x[idx] = old
        g[idx] = (fp - fm) / (2 * eps)
    return g


def test_backward_matches_finite_differences():
    rng = np.random.default_rng(7)
    N, D = 5, 3
    bn = m.BatchNorm1d(D)
    bn.gamma = rng.normal(size=D)
    bn.beta = rng.normal(size=D)
    x = rng.normal(size=(N, D))
    dout = rng.normal(size=(N, D))

    def loss():
        return float(np.sum(bn.forward(x) * dout))

    num_dx = numeric_grad(loss, x)
    num_dgamma = numeric_grad(loss, bn.gamma)
    num_dbeta = numeric_grad(loss, bn.beta)
    bn.forward(x)
    dx, dgamma, dbeta = bn.backward(dout)
    np.testing.assert_allclose(dx, num_dx, rtol=1e-5, atol=1e-7, err_msg="dx vs finite differences")
    np.testing.assert_allclose(dgamma, num_dgamma, rtol=1e-5, atol=1e-7, err_msg="dgamma vs finite differences")
    np.testing.assert_allclose(dbeta, num_dbeta, rtol=1e-5, atol=1e-7, err_msg="dbeta vs finite differences")
    np.testing.assert_allclose(dx.sum(axis=0), 0.0, atol=1e-10, err_msg="each column of dx must sum to 0")
