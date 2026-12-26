import itertools

import numpy as np
import torch
from torch.distributions import MultivariateNormal

from gymlib.loader import load_for

m = load_for(__file__)

TRUE_MEANS = np.array([[-5.0, 0.0], [5.0, 0.0], [0.0, 6.0]])
TRUE_COVS = np.array([[[1.0, 0.3], [0.3, 0.5]], [[0.6, 0.0], [0.0, 1.2]], [[0.8, -0.2], [-0.2, 0.8]]])
COUNTS = (150, 90, 60)


def three_clusters(seed):
    rng = np.random.default_rng(seed)
    X = np.vstack([rng.multivariate_normal(TRUE_MEANS[k], TRUE_COVS[k], size=c) for k, c in enumerate(COUNTS)])
    labels = np.repeat(np.arange(3), COUNTS)
    return X, labels


def random_params(rng, K=3, D=2):
    weights = rng.dirichlet(np.ones(K))
    means = rng.normal(scale=3.0, size=(K, D))
    A = rng.normal(size=(K, D, D))
    covs = A @ np.swapaxes(A, 1, 2) + 0.5 * np.eye(D)
    return weights, means, covs


def torch_e_step(X, weights, means, covs):
    Xt = torch.from_numpy(X)
    log_joint = torch.stack(
        [MultivariateNormal(torch.from_numpy(means[k]), torch.from_numpy(covs[k])).log_prob(Xt) for k in range(len(weights))],
        dim=1,
    ) + torch.log(torch.from_numpy(weights))
    lse = torch.logsumexp(log_joint, dim=1, keepdim=True)
    return torch.exp(log_joint - lse).numpy(), lse.sum().item()


def best_permutation(est, true):
    return min(itertools.permutations(range(len(true))), key=lambda p: np.abs(est[list(p)] - true).max())


def test_e_step_matches_torch():
    rng = np.random.default_rng(0)
    X = rng.normal(scale=3.0, size=(40, 2))
    weights, means, covs = random_params(rng)
    resp, ll = m.e_step(X, weights, means, covs)
    want_resp, want_ll = torch_e_step(X, weights, means, covs)
    assert resp.shape == (40, 3), f"resp shape {resp.shape}, expected (40, 3)"
    np.testing.assert_allclose(resp, want_resp, rtol=1e-9, atol=1e-12)
    assert isinstance(ll, float), f"log_likelihood must be a float, got {type(ll)}"
    assert abs(ll - want_ll) < 1e-8 * abs(want_ll), f"log-likelihood {ll}, expected {want_ll} (sum over points)"


def test_e_step_far_away_points_do_not_give_nan():
    rng = np.random.default_rng(1)
    weights, means, covs = random_params(rng)
    X = np.array([[1e3, -1e3], [0.0, 0.0], [-500.0, 200.0]])  # log densities of order -1e5
    resp, ll = m.e_step(X, weights, means, covs)
    assert np.all(np.isfinite(resp)), f"resp = {resp}: compute the responsibilities in log space (log-sum-exp)"
    np.testing.assert_allclose(resp.sum(axis=1), 1.0, rtol=1e-12)
    want_resp, want_ll = torch_e_step(X, weights, means, covs)
    np.testing.assert_allclose(resp, want_resp, atol=1e-12)
    assert np.isfinite(ll) and abs(ll - want_ll) < 1e-8 * abs(want_ll)


def test_m_step_matches_weighted_statistics():
    rng = np.random.default_rng(2)
    X = rng.normal(size=(30, 3))
    resp = rng.dirichlet(np.ones(4), size=30)
    reg = 1e-3
    weights, means, covs = m.m_step(X, resp, reg=reg)
    assert weights.shape == (4,) and means.shape == (4, 3) and covs.shape == (4, 3, 3), "wrong output shapes"
    for k in range(4):
        r = resp[:, k]
        mu = sum(r[n] * X[n] for n in range(30)) / r.sum()
        cov = sum(r[n] * np.outer(X[n] - mu, X[n] - mu) for n in range(30)) / r.sum() + reg * np.eye(3)
        np.testing.assert_allclose(weights[k], r.sum() / 30, rtol=1e-12, err_msg=f"weight {k}")
        np.testing.assert_allclose(means[k], mu, rtol=1e-10, atol=1e-12, err_msg=f"mean {k}")
        np.testing.assert_allclose(covs[k], cov, rtol=1e-10, atol=1e-12, err_msg=f"covariance {k} (+ reg * I)")


def test_m_step_with_hard_assignments():
    X, labels = three_clusters(3)
    resp = np.eye(3)[labels]
    weights, means, covs = m.m_step(X, resp, reg=1e-6)
    for k in range(3):
        Xk = X[labels == k]
        np.testing.assert_allclose(means[k], Xk.mean(axis=0), rtol=1e-10)
        np.testing.assert_allclose(covs[k], np.cov(Xk, rowvar=False, bias=True) + 1e-6 * np.eye(2), rtol=1e-8,
                                   err_msg="covariance divides by N_k (biased), plus reg * I")
    np.testing.assert_allclose(weights, np.array(COUNTS) / sum(COUNTS))


def test_farthest_point_init_picks_one_point_per_cluster():
    X, labels = three_clusters(4)
    for seed in range(5):
        init = m.farthest_point_init(X, 3, np.random.default_rng(seed))
        assert init.shape == (3, 2), f"init shape {init.shape}, expected (3, 2)"
        rows = [int(np.flatnonzero(np.all(X == c, axis=1))[0]) for c in init if np.any(np.all(X == c, axis=1))]
        assert len(rows) == 3, "initial means must be data points"
        assert sorted(labels[rows]) == [0, 1, 2], f"seed {seed}: chose points from clusters {labels[rows]}"


def test_fit_recovers_well_separated_clusters():
    X, _ = three_clusters(5)
    weights, means, covs, lls = m.fit_gmm(X, 3, np.random.default_rng(0))
    perm = list(best_permutation(means, TRUE_MEANS))
    err = np.abs(means[perm] - TRUE_MEANS).max()
    assert err < 0.35, f"fitted means {np.round(means, 2)} are {err:.2f} away from {TRUE_MEANS} (up to permutation)"
    np.testing.assert_allclose(weights[perm], np.array(COUNTS) / sum(COUNTS), atol=0.02)
    np.testing.assert_allclose(covs[perm], TRUE_COVS, atol=0.35)
    assert len(lls) < 200, "EM should stop early on easy data (improvement < tol)"


def test_log_likelihood_never_decreases():
    rng = np.random.default_rng(6)
    # Overlapping clusters and a poor start (all means in one corner): many EM iterations.
    X = np.vstack([rng.normal([0, 0], 1.0, (120, 2)), rng.normal([2.5, 1.0], 0.7, (80, 2)),
                   rng.normal([-1.0, 3.0], 1.2, (100, 2))])
    bad_init = np.array([[-3.0, -3.0], [-3.1, -3.0], [-3.0, -3.1]])
    _, _, _, lls = m.fit_gmm(X, 3, rng, n_iter=150, init_means=bad_init)
    lls = np.array(lls)
    assert len(lls) > 10, f"only {len(lls)} iterations from a poor start: did you stop too early?"
    drops = np.diff(lls)
    assert np.all(drops >= -1e-7 * np.abs(lls[1:])), (
        f"log-likelihood decreased by {-drops.min():.3e} at iteration {int(np.argmin(drops)) + 1}: EM must be monotone"
    )
    assert lls[-1] > lls[0] + 50, f"log-likelihood barely improved: {lls[0]:.1f} -> {lls[-1]:.1f}"


def test_single_component_is_the_sample_gaussian():
    X, _ = three_clusters(7)
    weights, means, covs, _ = m.fit_gmm(X, 1, np.random.default_rng(1), reg=1e-6)
    np.testing.assert_allclose(weights, [1.0])
    np.testing.assert_allclose(means[0], X.mean(axis=0), rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(covs[0], np.cov(X, rowvar=False, bias=True) + 1e-6 * np.eye(2), rtol=1e-8)
