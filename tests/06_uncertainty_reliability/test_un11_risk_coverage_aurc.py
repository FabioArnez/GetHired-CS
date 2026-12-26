import itertools

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def sorted_risk(conf, loss):
    """No ties: sort by confidence, keep the top k."""
    order = sorted(range(len(conf)), key=lambda i: -conf[i])
    return np.array([sum(loss[i] for i in order[:k]) / k for k in range(1, len(conf) + 1)])


def tie_averaged_risk(conf, loss):
    """Average of the sorted-risk curve over every ordering consistent with the confidences."""
    n = len(conf)
    curves = [
        [sum(loss[i] for i in perm[:k]) / k for k in range(1, n + 1)]
        for perm in itertools.permutations(range(n))
        if all(conf[perm[j]] >= conf[perm[j + 1]] for j in range(n - 1))
    ]
    return np.mean(curves, axis=0)


def test_docstring_examples():
    cov, risk = m.risk_coverage_curve(np.array([0.9, 0.8, 0.7, 0.6]), np.array([0.0, 0.0, 1.0, 0.0]))
    np.testing.assert_allclose(cov, [0.25, 0.5, 0.75, 1.0])
    np.testing.assert_allclose(risk, [0.0, 0.0, 1 / 3, 1 / 4])
    assert m.aurc(np.array([0.9, 0.8, 0.7, 0.6]), np.array([0.0, 0.0, 1.0, 0.0])) == pytest.approx(7 / 48)
    _, risk = m.risk_coverage_curve(np.array([0.9, 0.5, 0.5]), np.array([0.0, 1.0, 0.0]))
    np.testing.assert_allclose(risk, [0.0, 0.25, 1 / 3], err_msg="a tie must contribute its expected loss")
    assert m.aurc(np.array([0.9, 0.5, 0.5]), np.array([0.0, 1.0, 0.0])) == pytest.approx((0.25 + 1 / 3) / 3)


@pytest.mark.parametrize("seed", range(3))
def test_no_ties_matches_sorting(seed):
    rng = np.random.default_rng(seed)
    conf = rng.random(50)
    loss = (rng.random(50) < 0.3).astype(float)
    cov, risk = m.risk_coverage_curve(conf, loss)
    assert cov.shape == risk.shape == (50,)
    np.testing.assert_allclose(cov, np.arange(1, 51) / 50)
    np.testing.assert_allclose(risk, sorted_risk(conf, loss), rtol=1e-12)
    np.testing.assert_allclose(m.aurc(conf, loss), sorted_risk(conf, loss).mean(), rtol=1e-12)


@pytest.mark.parametrize("seed", range(4))
def test_ties_match_average_over_orderings(seed):
    rng = np.random.default_rng(seed + 10)
    conf = rng.choice([0.2, 0.5, 0.9], size=7)
    loss = rng.choice([0.0, 1.0], size=7)
    _, risk = m.risk_coverage_curve(conf, loss)
    np.testing.assert_allclose(risk, tie_averaged_risk(conf, loss), rtol=1e-10, err_msg=f"conf={conf}, loss={loss}")


def test_result_does_not_depend_on_input_order():
    rng = np.random.default_rng(20)
    conf = np.round(rng.random(200), 1)  # heavy ties, like verbalised confidences
    loss = (rng.random(200) < 0.25).astype(float)
    base = m.aurc(conf, loss)
    for _ in range(3):
        perm = rng.permutation(200)
        assert m.aurc(conf[perm], loss[perm]) == pytest.approx(base, rel=1e-12), "shuffling the data changed AURC"


def test_full_coverage_is_the_average_loss_and_general_losses_work():
    rng = np.random.default_rng(21)
    conf, loss = rng.random(30), rng.exponential(size=30)  # squared errors, NLLs... any loss
    _, risk = m.risk_coverage_curve(conf, loss)
    np.testing.assert_allclose(risk[-1], loss.mean())
    np.testing.assert_allclose(risk, sorted_risk(conf, loss), rtol=1e-12)


def test_oracle_ordering_has_the_lowest_aurc():
    rng = np.random.default_rng(22)
    n = 400
    loss = (rng.random(n) < 0.2).astype(float)
    oracle = m.aurc(-loss, loss)  # confidence = "is correct": every error ranked last
    n_ok = int((loss == 0).sum())
    closed_form = np.mean([max(0, k - n_ok) / k for k in range(1, n + 1)])
    np.testing.assert_allclose(oracle, closed_form, rtol=1e-12)
    noisy = m.aurc(-loss + rng.normal(scale=0.5, size=n), loss)  # an informative but imperfect score
    random = m.aurc(rng.random(n), loss)
    worst = m.aurc(loss, loss)
    assert oracle < noisy < random < worst, f"oracle {oracle:.3f}, noisy {noisy:.3f}, random {random:.3f}, worst {worst:.3f}"
    assert abs(random - loss.mean()) < 0.03, "a random ranking has risk ~ the error rate at every coverage"
