import math

import numpy as np
import pytest
import torch
from torch.distributions import MultivariateNormal, kl_divergence

from gymlib.loader import load_for

m = load_for(__file__)


def random_spd(rng, D, jitter=0.5):
    A = rng.normal(size=(D, D))
    return A @ A.T + jitter * np.eye(D)


def torch_mvn(mean, cov):
    return MultivariateNormal(torch.from_numpy(mean), covariance_matrix=torch.from_numpy(cov))


@pytest.fixture
def no_inverse(monkeypatch):
    """Switch off np.linalg.inv / det / slogdet / solve while the exercise code runs."""

    def forbidden(name):
        def f(*args, **kwargs):
            raise AssertionError(f"np.linalg.{name} is not allowed here: use np.linalg.cholesky and solve_lower")

        return f

    for name in ("inv", "det", "slogdet", "solve", "pinv"):
        monkeypatch.setattr(np.linalg, name, forbidden(name))


def test_docstring_examples(no_inverse):
    np.testing.assert_allclose(m.mvn_logpdf(np.zeros((1, 1)), np.zeros(1), np.eye(1)), [-0.5 * math.log(2 * math.pi)])
    got = m.gaussian_kl(np.zeros(1), np.eye(1), np.zeros(1), 4 * np.eye(1))
    assert abs(got - (math.log(2) + 1 / 8 - 1 / 2)) < 1e-12, f"KL(N(0,1) || N(0,4)) = {got}, expected 0.3181"
    got = m.gaussian_kl(np.zeros(1), 4 * np.eye(1), np.zeros(1), np.eye(1))
    assert abs(got - (-math.log(2) + 2 - 1 / 2)) < 1e-12, f"KL(N(0,4) || N(0,1)) = {got}, expected 0.8069"
    got = m.gaussian_entropy(np.eye(3))
    assert abs(got - 1.5 * (1 + math.log(2 * math.pi))) < 1e-12, f"entropy of N(0, I_3) = {got}, expected 4.2568"


def test_solve_lower_matches_numpy():
    rng = np.random.default_rng(0)
    for D in (1, 2, 5):
        L = np.linalg.cholesky(random_spd(rng, D))
        b = rng.normal(size=D)
        B = rng.normal(size=(D, 3))
        x = m.solve_lower(L, b)
        X = m.solve_lower(L, B)
        assert x.shape == (D,) and X.shape == (D, 3), f"solve_lower must keep the shape of B (D={D})"
        np.testing.assert_allclose(x, np.linalg.solve(L, b), rtol=1e-10, atol=1e-12, err_msg=f"vector RHS, D={D}")
        np.testing.assert_allclose(X, np.linalg.solve(L, B), rtol=1e-10, atol=1e-12, err_msg=f"matrix RHS, D={D}")


def test_logpdf_matches_torch(no_inverse):
    rng = np.random.default_rng(1)
    for D in (1, 3, 6):
        mean, cov = rng.normal(size=D), random_spd(rng, D)
        x = rng.normal(size=(10, D)) * 2
        got = m.mvn_logpdf(x, mean, cov)
        assert got.shape == (10,), f"mvn_logpdf must return shape (N,), got {got.shape}"
        want = torch_mvn(mean, cov).log_prob(torch.from_numpy(x)).numpy()
        np.testing.assert_allclose(got, want, rtol=1e-10, atol=1e-10, err_msg=f"D={D}")


def test_logpdf_tiny_and_huge_covariance(no_inverse):
    D = 50
    for scale in (1e-8, 1e8):  # det = 1e-400 (underflows) or 1e400 (overflows) in float64
        got = m.mvn_logpdf(np.zeros((1, D)), np.zeros(D), scale * np.eye(D))
        want = -0.5 * D * (math.log(2 * math.pi) + math.log(scale))
        assert np.isfinite(got[0]), f"cov = {scale:g} * I_50 gave {got[0]}: use 2 * sum(log(diag(L)))"
        np.testing.assert_allclose(got, [want], rtol=1e-10)


def test_kl_matches_torch(no_inverse):
    rng = np.random.default_rng(2)
    for D in (1, 2, 5):
        m0, m1 = rng.normal(size=D), rng.normal(size=D)
        c0, c1 = random_spd(rng, D), random_spd(rng, D)
        got = m.gaussian_kl(m0, c0, m1, c1)
        want = kl_divergence(torch_mvn(m0, c0), torch_mvn(m1, c1)).item()
        assert abs(got - want) < 1e-9 * max(1.0, abs(want)), f"D={D}: KL = {got}, expected {want} (torch)"


def test_kl_properties(no_inverse):
    rng = np.random.default_rng(3)
    mu, cov = rng.normal(size=4), random_spd(rng, 4)
    assert abs(m.gaussian_kl(mu, cov, mu, cov)) < 1e-10, "KL(p || p) must be 0"
    mu2, cov2 = rng.normal(size=4), random_spd(rng, 4)
    a, b = m.gaussian_kl(mu, cov, mu2, cov2), m.gaussian_kl(mu2, cov2, mu, cov)
    assert a > 0 and b > 0, "KL must be positive for different distributions"
    assert abs(a - b) > 1e-3, "KL is not symmetric: did you invert the wrong covariance?"


def test_kl_matches_monte_carlo():
    rng = np.random.default_rng(4)
    D, n = 3, 200_000
    m0, m1 = rng.normal(size=D), rng.normal(size=D)
    c0, c1 = random_spd(rng, D), random_spd(rng, D)
    x = m0 + rng.normal(size=(n, D)) @ np.linalg.cholesky(c0).T  # samples from N0
    xt = torch.from_numpy(x)
    log_ratio = (torch_mvn(m0, c0).log_prob(xt) - torch_mvn(m1, c1).log_prob(xt)).numpy()
    est, se = log_ratio.mean(), log_ratio.std() / math.sqrt(n)
    got = m.gaussian_kl(m0, c0, m1, c1)
    assert abs(got - est) < 5 * se, f"KL = {got:.4f}, Monte Carlo estimate {est:.4f} +- {se:.4f}"


def test_entropy_matches_torch(no_inverse):
    rng = np.random.default_rng(5)
    for D in (1, 4):
        cov = random_spd(rng, D)
        got = m.gaussian_entropy(cov)
        want = torch_mvn(np.zeros(D), cov).entropy().item()
        assert abs(got - want) < 1e-10, f"D={D}: entropy {got}, expected {want} (torch)"
