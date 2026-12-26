import math

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def auroc(ood_scores, is_ood):
    """Mann-Whitney AUROC with OoD as the positive class."""
    s, y = np.asarray(ood_scores, float), np.asarray(is_ood).astype(bool)
    pos, neg = s[y][:, None], s[~y][None, :]
    return float(np.mean((pos > neg) + 0.5 * (pos == neg)))


def test_docstring_examples():
    np.testing.assert_allclose(m.msp(np.array([[1000.0, 1000.0]])), [0.5])
    np.testing.assert_allclose(m.energy(np.array([[0.0, 0.0]])), [-math.log(2)])
    got = m.mahalanobis_score(np.array([[2.0, 0.0], [0.0, 2.0]]), np.zeros((1, 2)), np.diag([4.0, 1.0]))
    np.testing.assert_allclose(got, [1.0, 4.0], rtol=1e-10)


def test_msp_and_energy_match_brute_force():
    rng = np.random.default_rng(0)
    logits = rng.normal(scale=3.0, size=(20, 6))
    want_msp = [max(math.exp(v) for v in row) / sum(math.exp(v) for v in row) for row in logits]
    np.testing.assert_allclose(m.msp(logits), want_msp, rtol=1e-10)
    for T in (0.5, 1.0, 2.0):
        want = [-T * math.log(sum(math.exp(v / T) for v in row)) for row in logits]
        np.testing.assert_allclose(m.energy(logits, T), want, rtol=1e-10, err_msg=f"energy with T={T}")


def test_stable_for_huge_logits():
    logits = np.array([[1000.0, 1000.0, -1000.0], [-2000.0, 0.0, 0.0]])
    p = m.msp(logits)
    e = m.energy(logits)
    assert np.all(np.isfinite(p)) and np.all(np.isfinite(e)), f"msp {p}, energy {e}: subtract the max first"
    np.testing.assert_allclose(p, [0.5, 0.5])
    np.testing.assert_allclose(e, [-1000.0 - math.log(2), -math.log(2)])


def test_energy_keeps_the_magnitude_msp_discards():
    rng = np.random.default_rng(1)
    logits = rng.normal(size=(10, 4))
    np.testing.assert_allclose(m.msp(logits + 5.0), m.msp(logits), rtol=1e-12)
    np.testing.assert_allclose(m.energy(logits + 5.0), m.energy(logits) - 5.0, rtol=1e-12)
    np.testing.assert_allclose(m.energy(logits, T=1e-3), -logits.max(1), atol=1e-2, err_msg="T -> 0: -max logit")


def test_fit_mahalanobis_matches_loop():
    rng = np.random.default_rng(2)
    K, D, N = 3, 4, 90
    labels = np.repeat(np.arange(K), N // K)
    X = rng.normal(size=(N, D)) + 3.0 * labels[:, None]
    means, cov = m.fit_mahalanobis(X, labels)
    assert means.shape == (K, D) and cov.shape == (D, D)
    S = np.zeros((D, D))
    for k in range(K):
        np.testing.assert_allclose(means[k], X[labels == k].mean(0), rtol=1e-12)
        for x in X[labels == k]:
            S += np.outer(x - means[k], x - means[k])
    S /= N
    np.testing.assert_allclose(cov, S, rtol=1e-10, err_msg="pooled within-class covariance divided by N")
    lam = 0.3
    _, cov_s = m.fit_mahalanobis(X, labels, shrinkage=lam)
    np.testing.assert_allclose(cov_s, (1 - lam) * S + lam * np.trace(S) / D * np.eye(D), rtol=1e-10)


def test_mahalanobis_matches_inverse_brute_force():
    rng = np.random.default_rng(3)
    K, D = 4, 5
    means = rng.normal(size=(K, D)) * 3
    A = rng.normal(size=(D, D))
    cov = A @ A.T + 0.5 * np.eye(D)
    X = rng.normal(size=(30, D)) * 2
    P = np.linalg.inv(cov)  # fine in a test, avoid in the solution
    want = [min((x - mu) @ P @ (x - mu) for mu in means) for x in X]
    np.testing.assert_allclose(m.mahalanobis_score(X, means, cov), want, rtol=1e-8)
    np.testing.assert_allclose(
        m.mahalanobis_score(X, means, np.eye(D)),
        [min(np.sum((x - mu) ** 2) for mu in means) for x in X], rtol=1e-8,
        err_msg="identity covariance: squared Euclidean distance to the nearest mean",
    )


def test_mahalanobis_detects_off_manifold_ood():
    # ID: two elongated clusters (std 3 along axis 0, 0.1 along axis 1). OoD: small shifts along axis 1,
    # which a Euclidean detector barely notices but the covariance-aware one does.
    rng = np.random.default_rng(4)
    scale = np.array([3.0, 0.1])
    centres = np.array([[0.0, 0.0], [0.0, 5.0]])
    labels = np.repeat([0, 1], 300)
    train = centres[labels] + rng.normal(size=(600, 2)) * scale
    means, cov = m.fit_mahalanobis(train, labels, shrinkage=0.01)
    id_test = centres[np.repeat([0, 1], 200)] + rng.normal(size=(400, 2)) * scale
    ood = centres[np.repeat([0, 1], 200)] + np.array([0.0, 1.0]) + rng.normal(size=(400, 2)) * 0.1
    X = np.r_[id_test, ood]
    is_ood = np.r_[np.zeros(400), np.ones(400)]
    auc_maha = auroc(m.mahalanobis_score(X, means, cov), is_ood)
    auc_eucl = auroc(m.mahalanobis_score(X, means, np.eye(2)), is_ood)
    assert auc_maha > 0.95, f"Mahalanobis AUROC {auc_maha:.3f}"
    assert auc_maha > auc_eucl + 0.2, f"Mahalanobis {auc_maha:.3f} should beat Euclidean {auc_eucl:.3f}"


def test_shrinkage_rescues_a_singular_covariance():
    rng = np.random.default_rng(5)
    D, N = 40, 30  # more dimensions than samples: pooled covariance has rank <= N - K
    labels = np.repeat([0, 1], N // 2)
    X = rng.normal(size=(N, D))
    _, cov0 = m.fit_mahalanobis(X, labels, shrinkage=0.0)
    assert np.linalg.matrix_rank(cov0) <= N - 2
    means, cov = m.fit_mahalanobis(X, labels, shrinkage=0.1)
    scores = m.mahalanobis_score(rng.normal(size=(5, D)), means, cov)
    assert np.all(np.isfinite(scores)) and np.all(scores > 0)


@pytest.mark.parametrize("T", [1.0, 2.0])
def test_energy_separates_low_magnitude_ood_logits(T):
    rng = np.random.default_rng(6)
    id_logits = rng.normal(size=(300, 10))
    id_logits[np.arange(300), rng.integers(0, 10, 300)] += 8.0  # confident ID predictions
    ood_logits = rng.normal(size=(300, 10))  # flat, low-magnitude logits
    logits = np.r_[id_logits, ood_logits]
    is_ood = np.r_[np.zeros(300), np.ones(300)]
    assert auroc(m.energy(logits, T), is_ood) > 0.95, "OoD score = +energy (higher energy = more OoD)"
    assert auroc(-m.msp(logits), is_ood) > 0.95, "OoD score = -msp"
