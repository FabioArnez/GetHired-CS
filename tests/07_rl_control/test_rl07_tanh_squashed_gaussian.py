import math

import torch
from torch.distributions import AffineTransform, Normal, TanhTransform, TransformedDistribution

from gymlib.loader import load_for

m = load_for(__file__)


def params(seed, B=16, A=3):
    g = torch.Generator().manual_seed(seed)
    mu = (0.5 * torch.randn(B, A, generator=g, dtype=torch.float64)).requires_grad_()
    log_std = (-torch.rand(B, A, generator=g, dtype=torch.float64)).requires_grad_()  # std in (0.37, 1]
    return mu, log_std


def test_log_det_jacobian_matches_naive_and_is_stable():
    u = torch.linspace(-5, 5, 101, dtype=torch.float64)
    torch.testing.assert_close(m.tanh_log_det_jacobian(u), torch.log(1 - torch.tanh(u) ** 2), rtol=1e-9, atol=1e-9)
    big = torch.tensor([50.0, -50.0, 0.0])
    got = m.tanh_log_det_jacobian(big)
    assert torch.all(torch.isfinite(got)), f"got {got} for u = +-50: use 2 * (log 2 - u - softplus(-2u))"
    torch.testing.assert_close(got, torch.tensor([2 * math.log(2) - 100, 2 * math.log(2) - 100, 0.0]))


def test_log_prob_matches_torch_transformed_distribution():
    mu, log_std = params(0)
    action, log_prob = m.sample_action(mu, log_std, generator=torch.Generator().manual_seed(1))
    assert action.shape == (16, 3) and log_prob.shape == (16,), (
        f"expected action (B, A) = (16, 3) and log_prob (B,) = (16,), got {tuple(action.shape)}, {tuple(log_prob.shape)}"
    )
    assert torch.all(action.abs() < 1), "tanh-squashed actions must lie in (-1, 1)"
    ref = TransformedDistribution(Normal(mu, log_std.exp()), [TanhTransform()])
    torch.testing.assert_close(log_prob, ref.log_prob(action).sum(-1), rtol=1e-6, atol=1e-6,
                               msg="log_prob must include the tanh Jacobian correction and be summed over action dims")


def test_reparameterized_sample_uses_the_generator():
    mu, log_std = params(2)
    action, _ = m.sample_action(mu, log_std, generator=torch.Generator().manual_seed(5))
    eps = torch.randn(mu.shape, generator=torch.Generator().manual_seed(5), dtype=mu.dtype)
    torch.testing.assert_close(action, torch.tanh(mu + log_std.exp() * eps),
                               msg="draw eps = torch.randn(mu.shape, generator=generator, dtype=mu.dtype); a = tanh(mu + std * eps)")


def test_gradients_flow_through_the_sample():
    mu, log_std = params(3)
    action, log_prob = m.sample_action(mu, log_std, generator=torch.Generator().manual_seed(0))
    (action.sum() + log_prob.sum()).backward()
    for name, p in (("mu", mu), ("log_std", log_std)):
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}: use the reparameterization"


def test_rescaled_actions():
    mu, log_std = params(4, A=2)
    low, high = torch.tensor([-2.0, 0.0], dtype=torch.float64), torch.tensor([2.0, 10.0], dtype=torch.float64)
    action, log_prob = m.sample_action(mu, log_std, low, high, generator=torch.Generator().manual_seed(2))
    assert torch.all(action > low) and torch.all(action < high), "rescaled actions must lie in (low, high)"
    ref = TransformedDistribution(
        Normal(mu, log_std.exp()), [TanhTransform(), AffineTransform(loc=(high + low) / 2, scale=(high - low) / 2)]
    )
    torch.testing.assert_close(log_prob, ref.log_prob(action).sum(-1), rtol=1e-6, atol=1e-6,
                               msg="subtract sum(log((high - low) / 2)) for the affine rescale")
    # scalar bounds apply to every action dimension
    a1, lp1 = m.sample_action(mu, log_std, -3.0, 3.0, generator=torch.Generator().manual_seed(2))
    a0, lp0 = m.sample_action(mu, log_std, generator=torch.Generator().manual_seed(2))
    torch.testing.assert_close(a1, 3.0 * a0)
    torch.testing.assert_close(lp1, lp0 - 2 * math.log(3.0), msg="scalar low/high: the log(3) correction counts once per dim")


def test_deterministic_action_is_tanh_of_mean():
    mu, log_std = params(5)
    action, log_prob = m.sample_action(mu, log_std, deterministic=True)
    torch.testing.assert_close(action, torch.tanh(mu))
    want = (Normal(mu, log_std.exp()).log_prob(mu) - torch.log(1 - torch.tanh(mu) ** 2)).sum(-1)
    torch.testing.assert_close(log_prob, want)
    a, lp = m.sample_action(torch.zeros(1, 1), torch.zeros(1, 1), deterministic=True)
    torch.testing.assert_close(lp, torch.tensor([-0.5 * math.log(2 * math.pi)]))


def test_saturated_means_stay_finite():
    mu = torch.full((4, 2), 30.0, requires_grad=True)
    log_std = torch.full((4, 2), -3.0, requires_grad=True)
    action, log_prob = m.sample_action(mu, log_std, generator=torch.Generator().manual_seed(0))
    assert torch.all(torch.isfinite(log_prob)), f"log_prob = {log_prob} for mu = 30: the Jacobian term underflowed"
    log_prob.sum().backward()
    assert torch.all(torch.isfinite(mu.grad)) and torch.all(torch.isfinite(log_std.grad))
