import numpy as np
import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)

T = torch.tensor


def make_data(n, seed, sigma_factor=1.0, shuffle_sigma=False):
    """Heteroscedastic regression with Gaussian noise of std s_i; the model reports sigma_factor * s_i.

    shuffle_sigma=True permutes the reported sigmas: right on average, but uninformative per sample.
    """
    g = torch.Generator().manual_seed(seed)
    x = 4 * torch.rand(n, generator=g, dtype=torch.float64) - 2
    mu = torch.sin(x)
    s = 0.2 + 0.8 * torch.rand(n, generator=g, dtype=torch.float64)
    y = mu + s * torch.randn(n, generator=g, dtype=torch.float64)
    sigma = sigma_factor * s
    if shuffle_sigma:
        sigma = sigma[torch.randperm(n, generator=g)]
    return mu, sigma, y


def loop_quantile_calibration(mu, sigma, y, n_levels):
    u = torch.distributions.Normal(mu, sigma).cdf(y).numpy()
    levels = np.array([j / (n_levels + 1) for j in range(1, n_levels + 1)])
    observed = np.array([np.mean(u <= p) for p in levels])
    return levels, observed, float(np.mean(np.abs(observed - levels)))


def loop_ence(mu, sigma, y, n_bins):
    mu, sigma, y = mu.numpy(), sigma.numpy(), y.numpy()
    groups = np.array_split(np.argsort(sigma, kind="stable"), n_bins)
    rmv = np.array([np.sqrt(np.mean(sigma[g] ** 2)) for g in groups])
    rmse = np.array([np.sqrt(np.mean((y[g] - mu[g]) ** 2)) for g in groups])
    return rmv, rmse, float(np.mean(np.abs(rmv - rmse) / rmv))


def test_docstring_examples():
    mu, sigma, y = T([0.0, 1.0, 2.0, 3.0]), T([1.0, 2.0, 1.0, 0.5]), T([-1.0, 1.4, 2.5, 4.0])
    torch.testing.assert_close(m.pit(mu, sigma, y), T([0.158655, 0.579260, 0.691462, 0.977250]), atol=1e-5, rtol=0)
    levels, observed, ece = m.quantile_calibration(mu, sigma, y, n_levels=3)
    assert isinstance(ece, float), f"ece must be a Python float, got {type(ece)}"
    np.testing.assert_allclose(levels.double().numpy(), [0.25, 0.5, 0.75], atol=1e-7)
    np.testing.assert_allclose(observed.double().numpy(), [0.25, 0.25, 0.75], atol=1e-7)
    np.testing.assert_allclose(ece, 0.25 / 3, atol=1e-7)

    rmv, rmse, e = m.ence(torch.zeros(4), T([3.0, 1.0, 3.0, 1.0]), T([3.0, -2.0, -3.0, 2.0]), n_bins=2)
    assert isinstance(e, float), f"ence must be a Python float, got {type(e)}"
    np.testing.assert_allclose(rmv.double().numpy(), [1.0, 3.0], atol=1e-6, err_msg="rmv, bins sorted by sigma")
    np.testing.assert_allclose(rmse.double().numpy(), [2.0, 3.0], atol=1e-6, err_msg="rmse")
    np.testing.assert_allclose(e, 0.5, atol=1e-6)


def test_pit_matches_normal_cdf():
    mu, sigma, y = make_data(500, seed=0, sigma_factor=0.7)
    want = torch.distributions.Normal(mu, sigma).cdf(y)
    torch.testing.assert_close(m.pit(mu, sigma, y), want)


@pytest.mark.parametrize("n_levels", [1, 4, 19, 99])
def test_quantile_calibration_matches_loop_reference(n_levels):
    mu, sigma, y = make_data(1000, seed=n_levels, sigma_factor=0.8)
    levels, observed, ece = m.quantile_calibration(mu, sigma, y, n_levels=n_levels)
    r_levels, r_observed, r_ece = loop_quantile_calibration(mu, sigma, y, n_levels)
    assert levels.shape == observed.shape == (n_levels,), f"expected shapes ({n_levels},), got {levels.shape}"
    np.testing.assert_allclose(levels.double().numpy(), r_levels, atol=1e-7, err_msg="levels j / (n_levels + 1)")
    np.testing.assert_allclose(observed.double().numpy(), r_observed, atol=1e-7, err_msg="fraction of PITs <= level")
    np.testing.assert_allclose(ece, r_ece, atol=1e-7)


@pytest.mark.parametrize("n, n_bins", [(1000, 10), (103, 10), (103, 7), (50, 1)])
def test_ence_matches_loop_reference(n, n_bins):
    mu, sigma, y = make_data(n, seed=n + n_bins, sigma_factor=1.3)
    rmv, rmse, e = m.ence(mu, sigma, y, n_bins=n_bins)
    r_rmv, r_rmse, r_e = loop_ence(mu, sigma, y, n_bins)
    assert rmv.shape == rmse.shape == (n_bins,), f"expected shapes ({n_bins},), got {rmv.shape}"
    np.testing.assert_allclose(rmv.numpy(), r_rmv, rtol=1e-10, err_msg=f"rmv for n={n}, n_bins={n_bins}")
    np.testing.assert_allclose(rmse.numpy(), r_rmse, rtol=1e-10, err_msg=f"rmse for n={n}, n_bins={n_bins}")
    np.testing.assert_allclose(e, r_e, rtol=1e-10)


def test_metrics_do_not_depend_on_sample_order():
    mu, sigma, y = make_data(400, seed=7, sigma_factor=0.6)
    perm = torch.randperm(400, generator=torch.Generator().manual_seed(1))
    e1 = m.ence(mu, sigma, y)[2]
    e2 = m.ence(mu[perm], sigma[perm], y[perm])[2]
    np.testing.assert_allclose(e1, e2, rtol=1e-10, err_msg="ENCE bins by sorted sigma, not by position")
    q1 = m.quantile_calibration(mu, sigma, y)[2]
    q2 = m.quantile_calibration(mu[perm], sigma[perm], y[perm])[2]
    np.testing.assert_allclose(q1, q2, rtol=1e-10)


def test_calibrated_model_scores_near_zero():
    mu, sigma, y = make_data(20000, seed=1)
    _, _, q_ece = m.quantile_calibration(mu, sigma, y)
    _, _, e = m.ence(mu, sigma, y)
    assert q_ece < 0.01, f"calibrated model: quantile ECE should be close to 0, got {q_ece:.4f}"
    assert e < 0.05, f"calibrated model: ENCE should be close to 0, got {e:.4f}"


def test_overconfident_model():
    # Reported sigma is half the true noise: RMSE_b ~ 2 RMV_b in every bin, so ENCE ~ 1.
    mu, sigma, y = make_data(20000, seed=2, sigma_factor=0.5)
    levels, observed, q_ece = m.quantile_calibration(mu, sigma, y)
    _, _, e = m.ence(mu, sigma, y)
    assert observed[0] > levels[0] + 0.1 and observed[-1] < levels[-1] - 0.1, (
        f"over-confident: too many targets in both tails, observed {observed[0]:.3f} at p=0.05 "
        f"and {observed[-1]:.3f} at p=0.95"
    )
    assert q_ece > 0.08, f"expected a large quantile ECE, got {q_ece:.4f}"
    assert abs(e - 1.0) < 0.1, f"expected ENCE close to 1.0, got {e:.4f}"


def test_uninformative_sigma_fools_quantile_calibration_but_not_ence():
    # Shuffled sigmas: right on average (marginal PIT ~ uniform), useless per sample.
    mu, sigma, y = make_data(20000, seed=3, shuffle_sigma=True)
    _, _, q_ece = m.quantile_calibration(mu, sigma, y)
    _, rmse, e = m.ence(mu, sigma, y)
    assert q_ece < 0.03, f"marginal calibration looks fine with shuffled sigmas, got quantile ECE {q_ece:.4f}"
    assert e > 0.3, f"ENCE should expose uninformative sigmas, got {e:.4f}"
    assert rmse.max() / rmse.min() < 1.2, "with shuffled sigmas every bin has about the same RMSE"
