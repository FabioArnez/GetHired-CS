import math

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def kth_smallest(scores, alpha):
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha))
    return math.inf if k > n else sorted(scores)[k - 1]


def softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def synthetic_pool(n=4000, c=10, seed=0):
    """Labels come from softmax(z); the 'model' reports softmax(2 z): badly over-confident."""
    rng = np.random.default_rng(seed)
    z = rng.normal(scale=1.5, size=(n, c))
    true_p = softmax(z)
    labels = np.minimum((rng.random((n, 1)) > true_p.cumsum(1)).sum(1), c - 1)
    return softmax(2.0 * z), labels


def test_docstring_examples():
    assert m.conformal_quantile(np.arange(1.0, 11.0), 0.2) == 9.0
    assert m.conformal_quantile(np.arange(1.0, 6.0), 0.1) == math.inf
    np.testing.assert_allclose(m.aps_score_matrix(np.array([[0.4, 0.4, 0.2]])), [[0.4, 0.4, 1.0]])
    np.testing.assert_allclose(m.lac_score_matrix(np.array([[0.7, 0.2, 0.1]])), [[0.3, 0.8, 0.9]])


@pytest.mark.parametrize("n", [1, 5, 9, 10, 19, 50, 99, 100, 101, 500])
@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.2, 0.5])
def test_quantile_is_the_right_order_statistic(n, alpha):
    scores = np.random.default_rng(n).random(n)
    got, want = m.conformal_quantile(scores, alpha), kth_smallest(list(scores), alpha)
    assert got == want, (
        f"n={n}, alpha={alpha}: got {got}, expected the k-th smallest with k = ceil((n+1)(1-alpha)) "
        f"(np.quantile with method='higher' at level k/n returns the (k+1)-th smallest)"
    )


def test_aps_scores_match_loop_definition():
    rng = np.random.default_rng(1)
    probs = rng.dirichlet(np.ones(6), size=25)
    probs[0] = [0.3, 0.3, 0.2, 0.1, 0.05, 0.05]  # ties
    want = np.array([[sum(pj for pj in row if pj > py) + py for py in row] for row in probs])
    np.testing.assert_allclose(m.aps_score_matrix(probs), want, rtol=1e-12)
    np.testing.assert_allclose(m.lac_score_matrix(probs), 1 - probs)


@pytest.mark.parametrize("method", ["lac", "aps"])
def test_sets_are_thresholded_scores(method):
    probs, labels = synthetic_pool(n=600, seed=2)
    score_fn = m.lac_score_matrix if method == "lac" else m.aps_score_matrix
    sets, qhat = m.split_conformal(probs[:300], labels[:300], probs[300:], alpha=0.1, method=method)
    assert sets.shape == (300, 10) and sets.dtype == bool
    cal_scores = score_fn(probs[:300])[np.arange(300), labels[:300]]
    assert qhat == kth_smallest(list(cal_scores), 0.1)
    np.testing.assert_array_equal(sets, score_fn(probs[300:]) <= qhat)


@pytest.mark.parametrize("method", ["lac", "aps"])
@pytest.mark.parametrize("alpha", [0.1, 0.2])
def test_marginal_coverage_over_random_splits(method, alpha):
    # The model is miscalibrated on purpose: coverage must hold anyway (distribution-free).
    probs, labels = synthetic_pool(seed=3)
    rng = np.random.default_rng(4)
    n_cal, covs = 500, []
    for _ in range(100):
        perm = rng.permutation(len(labels))
        cal, test = perm[:n_cal], perm[n_cal:]
        sets, _ = m.split_conformal(probs[cal], labels[cal], probs[test], alpha, method)
        covs.append(sets[np.arange(len(test)), labels[test]].mean())
    cov = float(np.mean(covs))
    assert cov >= 1 - alpha - 0.01, f"{method}, alpha={alpha}: average coverage {cov:.4f} < {1 - alpha}"
    assert cov <= 1 - alpha + 1 / (n_cal + 1) + 0.015, f"{method}: coverage {cov:.4f} is needlessly conservative"


@pytest.mark.parametrize("method", ["lac", "aps"])
def test_sets_grow_as_alpha_decreases(method):
    probs, labels = synthetic_pool(n=1000, seed=5)
    previous = None
    for alpha in (0.4, 0.2, 0.1, 0.05, 0.01):
        sets, _ = m.split_conformal(probs[:500], labels[:500], probs[500:], alpha, method)
        if previous is not None:
            assert np.all(sets >= previous), f"{method}: the set at alpha={alpha} must contain the larger-alpha set"
        previous = sets


@pytest.mark.parametrize("method", ["lac", "aps"])
def test_sets_contain_every_higher_ranked_class(method):
    probs, labels = synthetic_pool(n=800, seed=6)
    sets, _ = m.split_conformal(probs[:400], labels[:400], probs[400:], 0.1, method)
    test_p = probs[400:]
    for i in range(len(test_p)):
        included = test_p[i][sets[i]]
        if included.size:
            assert np.all(sets[i][test_p[i] > included.min()]), "a set must include every class more likely than its members"


def test_lac_can_be_empty_while_aps_is_not():
    cal_probs = np.full((50, 10), 0.05 / 9)
    cal_probs[:, 0] = 0.95  # confident, correct calibration predictions
    cal_labels = np.zeros(50, dtype=int)
    test_probs = np.full((1, 10), 0.1)  # a maximally ambiguous test input
    lac_sets, lac_q = m.split_conformal(cal_probs, cal_labels, test_probs, 0.1, "lac")
    aps_sets, aps_q = m.split_conformal(cal_probs, cal_labels, test_probs, 0.1, "aps")
    np.testing.assert_allclose([lac_q, aps_q], [0.05, 0.95])
    assert not lac_sets.any(), "LAC: every class has score 0.9 > qhat = 0.05, the set is empty (do not force top-1)"
    assert aps_sets.all(), "APS: tied classes all have score 0.1 <= 0.95, the set is everything"


def test_unknown_method_raises():
    probs, labels = synthetic_pool(n=20, seed=7)
    with pytest.raises(ValueError):
        m.split_conformal(probs[:10], labels[:10], probs[10:], 0.1, method="raps")
