import numpy as np
import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def np_schedule(T, b0=1e-4, b1=0.02):
    """Independent float64 reference for every schedule quantity."""
    betas = np.linspace(b0, b1, T)
    alphas = 1.0 - betas
    ab = np.cumprod(alphas)
    ab_prev = np.concatenate([[1.0], ab[:-1]])
    post_var = betas * (1.0 - ab_prev) / (1.0 - ab)
    return {"betas": betas, "alphas": alphas, "alpha_bars": ab, "alpha_bars_prev": ab_prev, "posterior_variance": post_var}


def col(values, t, ndim, dtype=torch.float32):
    """values[t] as a tensor shaped (B, 1, ..., 1)."""
    return torch.tensor(values[t.numpy()], dtype=dtype).reshape(-1, *([1] * (ndim - 1)))


# ----------------------------------------------------------------------------- schedule


def test_linear_beta_schedule():
    b = m.linear_beta_schedule(10, 1e-4, 0.02)
    assert b.shape == (10,) and b.dtype == torch.float32, f"got {tuple(b.shape)} {b.dtype}"
    torch.testing.assert_close(b, torch.linspace(1e-4, 0.02, 10))
    torch.testing.assert_close(m.linear_beta_schedule(3, 0.1, 0.3), torch.tensor([0.1, 0.2, 0.3]))


def test_schedule_attributes():
    ddpm = m.DDPM(T=1000)
    ref = np_schedule(1000)
    assert ddpm.T == 1000
    for name, rtol in [("betas", 1e-5), ("alphas", 1e-5), ("alpha_bars", 1e-4), ("alpha_bars_prev", 1e-4),
                       ("posterior_variance", 1e-3)]:
        got = getattr(ddpm, name)
        assert got.shape == (1000,), f"{name} must have shape (T,), got {tuple(got.shape)}"
        torch.testing.assert_close(got.double(), torch.from_numpy(ref[name]), rtol=rtol, atol=1e-7, msg=name)
    assert ddpm.alpha_bars_prev[0] == 1.0, "alpha_bars_prev[0] must be 1 (nothing before the first step)"
    assert ddpm.posterior_variance[0] == 0.0, "posterior variance at t = 0 must be 0"
    assert ddpm.alpha_bars[-1] < 1e-4, "after 1000 steps almost no signal is left"
    assert (ddpm.posterior_variance <= ddpm.betas + 1e-8).all(), "beta_tilde_t <= beta_t"


# ----------------------------------------------------------------------------- forward process


def test_q_sample_formula_with_per_sample_t():
    ddpm = m.DDPM(T=1000)
    ref = np_schedule(1000)
    x0 = torch.randn(4, 2, 3, 3)
    noise = torch.randn(4, 2, 3, 3)
    t = torch.tensor([0, 10, 500, 999])
    ab = col(ref["alpha_bars"], t, 4)
    want = ab.sqrt() * x0 + (1 - ab).sqrt() * noise
    got = ddpm.q_sample(x0, t, noise)
    assert got.shape == x0.shape
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-4)


def test_q_sample_moments():
    ddpm = m.DDPM(T=1000)
    ab = float(np_schedule(1000)["alpha_bars"][300])
    n = 20_000
    x0 = torch.full((n, 1), 2.0)
    x_t = ddpm.q_sample(x0, torch.full((n,), 300, dtype=torch.long))  # noise drawn inside
    mean, var = x_t.mean().item(), x_t.var().item()
    assert abs(mean - 2.0 * ab**0.5) < 0.03, f"mean {mean:.3f}, expected sqrt(alpha_bar) * x0 = {2 * ab**0.5:.3f}"
    assert abs(var - (1 - ab)) < 0.03, f"variance {var:.3f}, expected 1 - alpha_bar = {1 - ab:.3f}"


# ----------------------------------------------------------------------------- training loss


def test_training_loss_formula():
    ddpm = m.DDPM(T=1000)
    ref = np_schedule(1000)
    torch.manual_seed(0)
    lin = nn.Linear(3, 3)

    def model(x, t):
        return lin(x) + t[:, None].float() / 1000

    x0, noise = torch.randn(5, 3), torch.randn(5, 3)
    t = torch.tensor([0, 1, 250, 700, 999])
    ab = col(ref["alpha_bars"], t, 2)
    x_t = ab.sqrt() * x0 + (1 - ab).sqrt() * noise
    want = F.mse_loss(model(x_t, t), noise)
    got = ddpm.training_loss(model, x0, t, noise)
    assert got.shape == (), "the loss must be a scalar"
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-4)
    got.backward()
    assert lin.weight.grad is not None and lin.weight.grad.abs().sum() > 0, "no gradient reached the model"
    oracle = ddpm.training_loss(lambda x, t: noise, x0, t, noise)
    assert oracle.item() == pytest.approx(0.0, abs=1e-12), "a perfect noise predictor must have zero loss"


def test_training_loss_draws_t_uniformly_from_0_to_T_minus_1():
    ddpm = m.DDPM(T=10)
    seen = {}

    def model(x, t):
        seen["t"] = t
        return torch.zeros_like(x)

    ddpm.training_loss(model, torch.zeros(2000, 1))
    t = seen["t"]
    assert t.shape == (2000,) and t.dtype == torch.int64, f"t must be (B,) int64, got {tuple(t.shape)} {t.dtype}"
    assert set(t.unique().tolist()) == set(range(10)), f"t must cover 0..T-1, saw {sorted(t.unique().tolist())}"


# ----------------------------------------------------------------------------- reverse process


def test_posterior_mean_with_an_oracle_noise_predictor():
    ddpm = m.DDPM(T=1000)
    ref = np_schedule(1000)
    x0, noise = torch.randn(6, 4, dtype=torch.float64), torch.randn(6, 4, dtype=torch.float64)
    t = torch.tensor([0, 1, 5, 100, 500, 999])
    ab, ab_prev, beta, alpha = (
        col(ref[k], t, 2, torch.float64) for k in ("alpha_bars", "alpha_bars_prev", "betas", "alphas")
    )
    x_t = ab.sqrt() * x0 + (1 - ab).sqrt() * noise
    # exact posterior q(x_{t-1} | x_t, x_0), written in terms of x_0 (not eps), in float64
    want_mean = ab_prev.sqrt() * beta / (1 - ab) * x0 + alpha.sqrt() * (1 - ab_prev) / (1 - ab) * x_t
    mean, var = ddpm.p_mean_variance(lambda x, tt: noise.float(), x_t.float(), t)
    assert mean.shape == x_t.shape
    torch.testing.assert_close(mean.double(), want_mean, atol=2e-4, rtol=1e-4)
    want_var = col(ref["posterior_variance"], t, 2).expand(6, 4)
    torch.testing.assert_close(torch.broadcast_to(var, (6, 4)), want_var, atol=1e-7, rtol=1e-3)


def test_p_sample_adds_noise_except_at_t0():
    ddpm = m.DDPM(T=10)
    ref = np_schedule(10)

    def model(x, t):
        return 0.1 * x

    x_t, noise = torch.randn(4, 2, 2), torch.randn(4, 2, 2)
    t = torch.tensor([0, 3, 0, 9])
    beta, alpha, ab = (col(ref[k], t, 3) for k in ("betas", "alphas", "alpha_bars"))
    mean = (x_t - beta / (1 - ab).sqrt() * model(x_t, t)) / alpha.sqrt()
    std = col(ref["posterior_variance"], t, 3).sqrt()
    got = ddpm.p_sample(model, x_t, t, noise)
    torch.testing.assert_close(got[t > 0], (mean + std * noise)[t > 0], atol=1e-5, rtol=1e-4)
    torch.testing.assert_close(got[t == 0], mean[t == 0], atol=1e-5, rtol=1e-4, msg="no noise at t = 0")


def test_sample_loop_runs_backwards_and_is_finite():
    ddpm = m.DDPM(T=50)
    steps = []

    def model(x, t):
        steps.append(int(t[0]))
        assert t.shape == (8,) and t.dtype == torch.int64
        return torch.zeros_like(x)

    torch.manual_seed(0)
    a = ddpm.sample(model, (8, 2))
    assert a.shape == (8, 2) and torch.isfinite(a).all()
    assert steps == list(range(49, -1, -1)), f"expected t = 49, 48, ..., 0; got {steps[:3]} ... {steps[-3:]}"
    torch.manual_seed(0)
    b = ddpm.sample(lambda x, t: torch.zeros_like(x), (8, 2))
    torch.testing.assert_close(a, b, msg="same seed, same samples")


def test_sampling_with_the_optimal_denoiser_recovers_a_point_mass():
    # If the data is always x0 = c, the Bayes-optimal noise predictor is known in closed form:
    # eps*(x_t, t) = (x_t - sqrt(ab_t) c) / sqrt(1 - ab_t). Sampling with it must land exactly on c.
    T = 100
    ddpm = m.DDPM(T=T)
    ab_all = torch.tensor(np_schedule(T)["alpha_bars"], dtype=torch.float32)
    c = torch.tensor([0.5, -1.0, 2.0])

    def eps_star(x, t):
        ab = ab_all[t][:, None]
        return (x - ab.sqrt() * c) / (1 - ab).sqrt()

    out = ddpm.sample(eps_star, (4, 3))
    torch.testing.assert_close(out, c.expand(4, 3), atol=2e-3, rtol=0,
                               msg="the whole reverse chain with the optimal denoiser should return c")
