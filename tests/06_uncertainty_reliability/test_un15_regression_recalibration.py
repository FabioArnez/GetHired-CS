import math

import numpy as np
import pytest
import torch
from torch.special import ndtr, ndtri

from gymlib.loader import load_for

m = load_for(__file__)

T = torch.tensor


def make_data(n, seed, sigma_factor=1.0, noise="gauss", shuffle_sigma=False):
    """Heteroscedastic regression with noise std s_i; the model reports N(mu, (sigma_factor * s_i)^2).

    noise="t3": Student-t noise with 3 degrees of freedom, rescaled to std s_i (right variance, wrong shape).
    shuffle_sigma=True permutes the reported sigmas: right on average, uninformative per sample.
    Returns (mu, sigma, y, s) with s the true noise std.
    """
    g = torch.Generator().manual_seed(seed)
    x = 4 * torch.rand(n, generator=g, dtype=torch.float64) - 2
    mu = torch.sin(x)
    s = 0.2 + 0.8 * torch.rand(n, generator=g, dtype=torch.float64)
    eps = torch.randn(n, generator=g, dtype=torch.float64)
    if noise == "t3":
        chi2 = torch.randn(n, 3, generator=g, dtype=torch.float64).pow(2).sum(1)
        eps = eps / torch.sqrt(chi2 / 3) / math.sqrt(3.0)  # Var[t_3] = 3
    y = mu + s * eps
    sigma = sigma_factor * s
    if shuffle_sigma:
        sigma = sigma[torch.randperm(n, generator=g)]
    return mu, sigma, y, s


def split(n_cal, n_test, seed, **kw):
    mu, sigma, y, s = make_data(n_cal + n_test, seed, **kw)
    cal, test = slice(0, n_cal), slice(n_cal, None)
    return (mu[cal], sigma[cal], y[cal]), (mu[test], sigma[test], y[test], s[test])


def gaussian_nll(mu, sigma, y, scale):
    return float((torch.log(scale * sigma) + 0.5 * ((y - mu) / (scale * sigma)) ** 2).mean())


def quantile_ece(u, n_levels=19):
    """Quantile calibration error of PIT values u (un14)."""
    levels = torch.arange(1, n_levels + 1, dtype=torch.float64) / (n_levels + 1)
    observed = (u.double()[None, :] <= levels[:, None]).double().mean(1)
    return float((observed - levels).abs().mean())


# ---------------------------------------------------------------- sigma scaling


@pytest.mark.parametrize("factor", [0.5, 2.0])
def test_sigma_scale_recovers_known_factor(factor):
    (mu, sigma, y), _ = split(4000, 0, seed=1, sigma_factor=factor)
    s = m.fit_sigma_scale(mu, sigma, y)
    assert isinstance(s, float), f"return a Python float, got {type(s)}"
    assert abs(s - 1 / factor) / (1 / factor) < 0.05, (
        f"sigma reported at {factor} x the true noise: expected s close to {1 / factor}, got {s:.4f}"
    )


def test_sigma_scale_minimizes_nll_compared_with_a_grid():
    (mu, sigma, y), _ = split(2000, 0, seed=2, sigma_factor=0.6, noise="t3")
    s = m.fit_sigma_scale(mu, sigma, y)
    grid = np.exp(np.linspace(np.log(0.2), np.log(10.0), 2000))
    best = min(gaussian_nll(mu, sigma, y, t) for t in grid)
    got = gaussian_nll(mu, sigma, y, s)
    assert got <= best + 1e-6, f"NLL at your s={s:.4f} is {got:.6f}, but a grid search reaches {best:.6f}"


def test_sigma_scale_inputs_untouched_and_no_grad_leak():
    (mu, sigma, y), _ = split(500, 0, seed=3, sigma_factor=0.5)
    mu, sigma = mu.clone().requires_grad_(True), sigma.clone().requires_grad_(True)
    before = (mu.detach().clone(), sigma.detach().clone(), y.clone())
    s = m.fit_sigma_scale(mu, sigma, y)
    assert s > 0
    for name, t, b in zip(("mu", "sigma", "y"), (mu, sigma, y), before):
        assert torch.equal(t.detach(), b), f"fit_sigma_scale must not modify {name}"
    assert mu.grad is None and sigma.grad is None, "gradients leaked into the inputs: detach them"


# ---------------------------------------------------------------- quantile recalibration


def test_docstring_example():
    u = T([0.1, 0.4, 0.5, 0.8], dtype=torch.float64)
    rc = m.QuantileRecalibrator().fit(torch.zeros(4, dtype=torch.float64), torch.ones(4, dtype=torch.float64), ndtri(u))
    assert isinstance(rc, m.QuantileRecalibrator), "fit must return self"
    torch.testing.assert_close(rc.pits, u, msg="self.pits: the sorted calibration PITs")
    z3, o3 = torch.zeros(3, dtype=torch.float64), torch.ones(3, dtype=torch.float64)
    got = rc.cdf(z3, o3, ndtri(T([0.05, 0.45, 0.9], dtype=torch.float64)))
    np.testing.assert_allclose(got.double().numpy(), [0.0, 0.5, 1.0], atol=1e-12, err_msg="R(p) = #{u_i <= p} / n")
    q = rc.quantile(z3[:1], o3[:1], 0.5)
    np.testing.assert_allclose(q.double().numpy(), [float(ndtri(T(0.45, dtype=torch.float64)))], atol=1e-9,
                               err_msg="Q(0.5) = 0.45 (linear interpolation), then mu + sigma * ndtri(0.45)")


def test_fit_stores_sorted_detached_pits():
    (mu, sigma, y), _ = split(300, 0, seed=4, sigma_factor=0.7)
    mu = mu.clone().requires_grad_(True)
    rc = m.QuantileRecalibrator().fit(mu, sigma, y)
    want = torch.sort(ndtr((y - mu.detach()) / sigma)).values
    assert rc.pits.shape == (300,), f"self.pits should have shape (300,), got {tuple(rc.pits.shape)}"
    torch.testing.assert_close(rc.pits, want, msg="self.pits must be the calibration PITs sorted ascending")
    assert not rc.pits.requires_grad, "store the PITs detached"


def test_cdf_and_quantile_match_reference():
    (mu, sigma, y), (mu_t, sigma_t, y_t, _) = split(777, 200, seed=5, sigma_factor=0.6, noise="t3")
    rc = m.QuantileRecalibrator().fit(mu, sigma, y)
    cal_u = ndtr((y - mu) / sigma)
    new_u = ndtr((y_t - mu_t) / sigma_t)
    want = (cal_u[None, :] <= new_u[:, None]).double().mean(1)
    np.testing.assert_allclose(rc.cdf(mu_t, sigma_t, y_t).double().numpy(), want.numpy(), atol=1e-12,
                               err_msg="cdf: fraction of calibration PITs <= the new point's PIT")
    for tau in (0.05, 0.3, 0.5, 0.9):
        q_level = np.quantile(cal_u.numpy(), tau)  # linear interpolation, like torch.quantile
        want_q = mu_t + sigma_t * ndtri(T(q_level, dtype=torch.float64))
        np.testing.assert_allclose(rc.quantile(mu_t, sigma_t, tau).double().numpy(), want_q.numpy(), rtol=1e-9,
                                   err_msg=f"quantile at tau={tau}")


def test_quantile_and_cdf_are_consistent():
    (mu, sigma, y), (mu_t, sigma_t, _, _) = split(500, 50, seed=6, sigma_factor=1.5)
    rc = m.QuantileRecalibrator().fit(mu, sigma, y)
    taus = [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
    qs = torch.stack([rc.quantile(mu_t, sigma_t, tau) for tau in taus])
    assert torch.all(qs[1:] >= qs[:-1]), "recalibrated quantiles must increase with tau"
    for tau, q in zip(taus, qs):
        back = rc.cdf(mu_t, sigma_t, q)
        assert torch.all((back - tau).abs() <= 1 / 500 + 1e-9), (
            f"R(F(quantile(tau))) should be within 1/n of tau={tau}, got {back[:3].tolist()} ..."
        )


def test_sigma_scaling_cannot_fix_heavy_tails_but_quantile_recalibration_can():
    (mu, sigma, y), (mu_t, sigma_t, y_t, _) = split(10000, 10000, seed=7, sigma_factor=0.5, noise="t3")
    s = m.fit_sigma_scale(mu, sigma, y)
    nll_base, nll_scaled = gaussian_nll(mu_t, sigma_t, y_t, 1.0), gaussian_nll(mu_t, sigma_t, y_t, s)
    assert nll_scaled < nll_base - 0.2, f"sigma scaling should cut the test NLL: {nll_base:.3f} -> {nll_scaled:.3f}"
    # The NLL-optimal s matches the variance, which the t_3 tails inflate: the Gaussian is then too
    # wide for the bulk, and the quantile ECE stays high (it can even get worse than before scaling).
    scaled = quantile_ece(ndtr((y_t - mu_t) / (s * sigma_t)))
    recal = quantile_ece(m.QuantileRecalibrator().fit(mu, sigma, y).cdf(mu_t, sigma_t, y_t))
    assert scaled > 0.03, f"one scale factor cannot fix the t_3 shape, expected ECE > 0.03, got {scaled:.4f}"
    assert recal < 0.015, f"quantile recalibration should fix the shape: test quantile ECE {recal:.4f}"


def test_recalibrated_interval_reaches_nominal_coverage():
    (mu, sigma, y), (mu_t, sigma_t, y_t, _) = split(10000, 10000, seed=8, sigma_factor=0.5, noise="t3")
    rc = m.QuantileRecalibrator().fit(mu, sigma, y)
    lo, hi = rc.interval(mu_t, sigma_t, alpha=0.1)
    cov = float(((y_t >= lo) & (y_t <= hi)).double().mean())
    z = float(ndtri(T(0.95, dtype=torch.float64)))
    base_cov = float(((y_t - mu_t).abs() <= z * sigma_t).double().mean())
    assert base_cov < 0.8, f"the over-confident base 90% interval should under-cover, got {base_cov:.3f}"
    assert abs(cov - 0.9) < 0.015, f"recalibrated 90% interval: expected coverage close to 0.9, got {cov:.3f}"


def test_marginal_coverage_is_not_conditional_coverage():
    # Uninformative (shuffled) sigmas: recalibration fixes the average, not each sample.
    (mu, sigma, y), (mu_t, sigma_t, y_t, s_t) = split(10000, 10000, seed=9, shuffle_sigma=True)
    rc = m.QuantileRecalibrator().fit(mu, sigma, y)
    lo, hi = rc.interval(mu_t, sigma_t, alpha=0.1)
    inside = ((y_t >= lo) & (y_t <= hi)).double()
    quiet, noisy = s_t < torch.quantile(s_t, 0.2), s_t > torch.quantile(s_t, 0.8)
    marginal, cov_quiet, cov_noisy = float(inside.mean()), float(inside[quiet].mean()), float(inside[noisy].mean())
    assert abs(marginal - 0.9) < 0.015, f"marginal coverage should be close to 0.9, got {marginal:.3f}"
    assert cov_quiet > 0.97 and cov_noisy < 0.85, (
        f"coverage on the quietest 20%: {cov_quiet:.3f}, on the noisiest 20%: {cov_noisy:.3f} "
        "(an uninformative sigma cannot give conditional coverage)"
    )
