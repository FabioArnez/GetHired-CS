import math

import numpy as np
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

KEYS = ("W1", "b1", "W2", "b2")


def random_problem(seed=0, N=7, D=4, H=5, C=3):
    rng = np.random.default_rng(seed)
    params = {
        "W1": rng.normal(size=(D, H)),
        "b1": rng.normal(size=H) * 0.1,
        "W2": rng.normal(size=(H, C)),
        "b2": rng.normal(size=C) * 0.1,
    }
    X = rng.normal(size=(N, D))
    y = rng.integers(0, C, size=N)
    return params, X, y


def torch_reference(params, X, y):
    """Loss and gradients from PyTorch autograd (float64)."""
    t = {k: torch.tensor(v, dtype=torch.float64, requires_grad=True) for k, v in params.items()}
    Xt = torch.tensor(X, dtype=torch.float64)
    logits = torch.relu(Xt @ t["W1"] + t["b1"]) @ t["W2"] + t["b2"]
    loss = F.cross_entropy(logits, torch.tensor(y, dtype=torch.long))
    loss.backward()
    return loss.item(), {k: v.grad.numpy() for k, v in t.items()}, logits.detach().numpy()


def make_spirals(n, rng, noise=0.05):
    """Two interleaved spirals (one turn each): a linear classifier gets about 80% here."""
    half = n // 2
    t = np.sqrt(rng.uniform(0, 1, half)) * 2 * np.pi
    arm = np.c_[t * np.cos(t), t * np.sin(t)] / (2 * np.pi)
    X = np.vstack([arm, -arm]) + noise * rng.normal(size=(2 * half, 2))
    y = np.r_[np.zeros(half, dtype=int), np.ones(half, dtype=int)]
    return X, y


def test_zero_output_layer_gives_log_num_classes():
    params, X, y = random_problem(1, C=3)
    params["W2"][:] = 0.0
    params["b2"][:] = 0.0
    loss, _ = m.forward(params, X, y)
    assert isinstance(loss, float), f"forward must return the loss as a Python float, got {type(loss)}"
    assert abs(loss - math.log(3)) < 1e-12, f"all-zero logits: loss {loss}, expected log(3) = {math.log(3)}"


def test_loss_matches_torch_cross_entropy():
    for seed in range(3):
        params, X, y = random_problem(seed)
        loss, _ = m.forward(params, X, y)
        want, _, _ = torch_reference(params, X, y)
        assert abs(loss - want) < 1e-10, f"seed {seed}: loss {loss}, expected {want} (F.cross_entropy)"


def test_loss_is_stable_for_huge_logits():
    params, X, y = random_problem(2)
    params["W2"] *= 1e4  # logits of order 1e4: naive exp overflows
    loss, cache = m.forward(params, X, y)
    want, grads_ref, _ = torch_reference(params, X, y)
    assert np.isfinite(loss), f"loss is {loss}: subtract the row max before exp (stable log-softmax)"
    np.testing.assert_allclose(loss, want, rtol=1e-9)
    grads = m.backward(params, cache)
    for k in KEYS:
        assert np.all(np.isfinite(grads[k])), f"grads[{k!r}] has inf/nan for large logits"


def test_grad_keys_and_shapes():
    params, X, y = random_problem(3, N=6, D=4, H=5, C=3)
    _, cache = m.forward(params, X, y)
    grads = m.backward(params, cache)
    assert set(grads) == set(KEYS), f"grads must have keys {KEYS}, got {sorted(grads)}"
    for k in KEYS:
        assert grads[k].shape == params[k].shape, f"grads[{k!r}].shape = {grads[k].shape}, expected {params[k].shape}"


def test_grads_match_torch_autograd():
    for seed in range(3):
        params, X, y = random_problem(seed, N=9, D=3, H=6, C=4)
        _, cache = m.forward(params, X, y)
        grads = m.backward(params, cache)
        _, want, _ = torch_reference(params, X, y)
        for k in KEYS:
            np.testing.assert_allclose(
                grads[k], want[k], rtol=1e-9, atol=1e-12, err_msg=f"seed {seed}: gradient for {k} is wrong"
            )


def test_grads_match_finite_differences():
    params, X, y = random_problem(4, N=5, D=3, H=4, C=3)
    _, cache = m.forward(params, X, y)
    grads = m.backward(params, cache)
    eps = 1e-6
    for k in KEYS:
        p = params[k]
        num = np.zeros_like(p)
        for idx in np.ndindex(p.shape):
            old = p[idx]
            p[idx] = old + eps
            lp, _ = m.forward(params, X, y)
            p[idx] = old - eps
            lm, _ = m.forward(params, X, y)
            p[idx] = old
            num[idx] = (lp - lm) / (2 * eps)
        rel = np.max(np.abs(num - grads[k]) / np.maximum(np.abs(num) + np.abs(grads[k]), 1e-12))
        assert rel < 1e-6, f"grads[{k!r}] disagrees with central differences: max relative error {rel:.2e}"


def test_backward_is_repeatable():
    params, X, y = random_problem(5)
    _, cache = m.forward(params, X, y)
    g1 = m.backward(params, cache)
    g2 = m.backward(params, cache)
    for k in KEYS:
        np.testing.assert_allclose(g2[k], g1[k], err_msg=f"calling backward twice changed {k}: do not modify the cache in place")


def test_gradient_uses_the_batch_mean():
    # Duplicating the batch leaves the mean loss, and hence every gradient, unchanged.
    params, X, y = random_problem(6)
    _, c1 = m.forward(params, X, y)
    _, c2 = m.forward(params, np.vstack([X, X]), np.r_[y, y])
    g1, g2 = m.backward(params, c1), m.backward(params, c2)
    for k in KEYS:
        np.testing.assert_allclose(g2[k], g1[k], rtol=1e-10, err_msg=f"{k}: gradient changed when the batch was duplicated (missing 1/N?)")


def test_predict_is_argmax_of_logits():
    params, X, _ = random_problem(7, N=20)
    _, _, logits = torch_reference(params, X, np.zeros(20, dtype=int))
    got = m.predict(params, X)
    assert got.shape == (20,), f"predict must return shape (N,), got {got.shape}"
    np.testing.assert_array_equal(got, logits.argmax(axis=1))


def test_gradient_descent_with_your_backward_learns_spirals():
    X, y = make_spirals(200, np.random.default_rng(0))
    params = m.init_params(2, 64, 2, np.random.default_rng(1))
    first = None
    for _ in range(300):
        loss, cache = m.forward(params, X, y)
        first = loss if first is None else first
        grads = m.backward(params, cache)
        for k in KEYS:
            params[k] -= 1.0 * grads[k]
    acc = np.mean(m.predict(params, X) == y)
    assert acc > 0.9, f"300 steps of GD (lr=1.0, hidden=64) reached accuracy {acc:.3f}, expected > 0.9"


def test_train_returns_losses_and_learns():
    X, y = make_spirals(200, np.random.default_rng(2))
    params, losses = m.train(X, y, hidden=64, lr=1.0, n_steps=300, rng=np.random.default_rng(3))
    assert set(params) == set(KEYS), f"train must return params with keys {KEYS}"
    assert len(losses) == 300, f"expected 300 losses (one per step), got {len(losses)}"
    assert losses[-1] < 0.5 * losses[0], f"loss went from {losses[0]:.3f} to {losses[-1]:.3f}"
    acc = np.mean(m.predict(params, X) == y)
    assert acc > 0.9, f"training accuracy {acc:.3f} on two spirals, expected > 0.9"
