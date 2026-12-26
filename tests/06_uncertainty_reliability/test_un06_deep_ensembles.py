import math

import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


class Fixed(nn.Module):
    """A fake member that predicts the same (mu, var) for every input."""

    def __init__(self, mu, var):
        super().__init__()
        self.mu, self.log_var = float(mu), math.log(var)

    def forward(self, x):
        n = x.shape[0]
        return torch.full((n, 1), self.mu), torch.full((n, 1), self.log_var)


def test_forward_shapes_and_layers():
    torch.manual_seed(0)
    model = m.GaussianMLP(1, hidden=16)
    mu, log_var = model(torch.randn(7, 1))
    assert mu.shape == (7, 1) and log_var.shape == (7, 1), f"got {tuple(mu.shape)}, {tuple(log_var.shape)}"
    mu3, _ = m.GaussianMLP(3)(torch.randn(4, 3))
    assert mu3.shape == (4, 1)
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params == (1 * 16 + 16) + (16 * 16 + 16) + (16 * 2 + 2), "use the documented layer sizes"


def test_log_var_is_clamped():
    model = m.GaussianMLP(1, hidden=8)
    with torch.no_grad():
        for p in model.parameters():
            p.fill_(50.0)
    _, log_var = model(torch.ones(3, 1))
    assert torch.all(log_var <= 10.0) and torch.all(log_var >= -10.0)


def test_gaussian_nll_matches_torch():
    g = torch.Generator().manual_seed(0)
    mu, y = torch.randn(32, 1, generator=g), torch.randn(32, 1, generator=g)
    log_var = torch.randn(32, 1, generator=g)
    got = m.gaussian_nll(mu, log_var, y)
    want = F.gaussian_nll_loss(mu, y, log_var.exp(), full=False, reduction="mean")
    assert got.dim() == 0, "return a scalar tensor (the batch mean)"
    torch.testing.assert_close(got, want)


def test_gaussian_nll_is_the_negative_log_density():
    mu, log_var, y = torch.tensor([[0.5]]), torch.tensor([[math.log(2.0)]]), torch.tensor([[1.5]])
    log_density = torch.distributions.Normal(0.5, math.sqrt(2.0)).log_prob(torch.tensor(1.5))
    want = -log_density - 0.5 * math.log(2 * math.pi)  # the constant is dropped (full=False)
    torch.testing.assert_close(m.gaussian_nll(mu, log_var, y), want)


def test_ensemble_combination_is_the_mixture_moments():
    members = [Fixed(0.0, 1.0), Fixed(2.0, 3.0)]
    x = torch.zeros(4, 1)
    mean, alea, epi, total = m.ensemble_predict(members, x)
    for name, t, v in (("mean", mean, 1.0), ("aleatoric", alea, 2.0), ("epistemic", epi, 1.0), ("total", total, 3.0)):
        assert t.shape == (4, 1), f"{name} must have shape (N, 1)"
        torch.testing.assert_close(t, torch.full((4, 1), v), msg=f"{name}: expected {v}")


def test_total_variance_equals_brute_force_mixture_variance():
    g = torch.Generator().manual_seed(1)
    mus, variances = torch.randn(5, generator=g), torch.rand(5, generator=g) + 0.1
    members = [Fixed(mu, var) for mu, var in zip(mus.tolist(), variances.tolist())]
    _, _, epi, total = m.ensemble_predict(members, torch.zeros(1, 1))
    second_moment = (variances + mus**2).mean()  # E[y^2] of the uniform mixture
    torch.testing.assert_close(total[0, 0], second_moment - mus.mean() ** 2, rtol=1e-5, atol=1e-6)
    torch.testing.assert_close(epi[0, 0], mus.var(unbiased=False), msg="epistemic divides by M, not M - 1")


@pytest.fixture(scope="module")
def trained():
    g = torch.Generator().manual_seed(0)
    x = torch.rand(64, 1, generator=g) * 2 - 1  # training data only in [-1, 1]
    noise_std = 0.02 + 0.2 * (x + 1) / 2  # heteroscedastic: noisier on the right
    y = torch.sin(3 * x) + noise_std * torch.randn(64, 1, generator=g)
    return m.train_ensemble(x, y, n_members=5, steps=300, lr=1e-2, seed=0)


def test_members_are_distinct_and_fit_the_data(trained):
    assert len(trained) == 5 and all(isinstance(mod, m.GaussianMLP) for mod in trained)
    w0, w1 = next(trained[0].parameters()), next(trained[1].parameters())
    assert not torch.allclose(w0, w1), "members must start from different seeds (seed + k)"
    x_in = torch.linspace(-1, 1, 50)[:, None]
    mean, *_ = m.ensemble_predict(trained, x_in)
    mse = ((mean - torch.sin(3 * x_in)) ** 2).mean().item()
    assert mse < 0.03, f"ensemble mean should fit sin(3x) on [-1, 1]; MSE = {mse:.4f}"


def test_epistemic_grows_away_from_data(trained):
    _, _, epi_in, _ = m.ensemble_predict(trained, torch.linspace(-1, 1, 50)[:, None])
    _, _, epi_out, _ = m.ensemble_predict(trained, torch.linspace(2.5, 3.5, 50)[:, None])
    ratio = (epi_out.mean() / epi_in.mean()).item()
    assert ratio > 5, f"epistemic variance far from the data should dwarf the in-range one; ratio = {ratio:.1f}"


def test_aleatoric_tracks_the_noise_level(trained):
    _, alea_left, _, _ = m.ensemble_predict(trained, torch.linspace(-1, -0.7, 20)[:, None])
    _, alea_right, _, _ = m.ensemble_predict(trained, torch.linspace(0.7, 1, 20)[:, None])
    ratio = (alea_right.mean() / alea_left.mean()).item()
    assert ratio > 3, f"noise is ~10x larger (in std) on the right; aleatoric variance ratio = {ratio:.1f}"
