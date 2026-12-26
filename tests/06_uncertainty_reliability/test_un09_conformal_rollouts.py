import math

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def kth_column_smallest(errors, alpha):
    n, H = errors.shape
    k = math.ceil((n + 1) * (1 - alpha))
    return np.array([math.inf if k > n else sorted(errors[:, h])[k - 1] for h in range(H)])


def rollout_pool(n=3000, H=8, D=2, seed=0, independent=False):
    """Predictions and truths whose errors grow with the horizon.

    Default: the error is a random walk in R^D (compounding model error, strongly correlated across h).
    independent=True: fresh Gaussian errors at every step with the same growing scale.
    """
    rng = np.random.default_rng(seed)
    if independent:
        err = rng.normal(size=(n, H, D)) * (0.1 * np.sqrt(np.arange(1, H + 1)))[None, :, None]
    else:
        err = rng.normal(scale=0.1, size=(n, H, D)).cumsum(axis=1)
    pred = rng.normal(size=(n, H, D))
    return pred, pred - err


def split_coverages(errors, alpha, radii_fn, n_cal=1000, n_splits=50, seed=1):
    rng = np.random.default_rng(seed)
    per_step, joint = [], []
    for _ in range(n_splits):
        perm = rng.permutation(len(errors))
        cal, test = perm[:n_cal], perm[n_cal:]
        p, j = m.coverage(errors[test], radii_fn(errors[cal], alpha))
        per_step.append(p)
        joint.append(j)
    return np.mean(per_step, axis=0), float(np.mean(joint))


def test_docstring_examples():
    cal = np.arange(1.0, 11.0)[:, None] * np.array([1.0, 2.0])
    np.testing.assert_allclose(m.conformal_radii(cal, 0.2), [9.0, 18.0])
    np.testing.assert_allclose(m.bonferroni_radii(cal, 0.2), [10.0, 20.0])
    assert np.all(np.isinf(m.bonferroni_radii(cal, 0.1))), "k > n: the radii must be infinite"


def test_rollout_errors_match_loop():
    rng = np.random.default_rng(0)
    pred, true = rng.normal(size=(5, 4, 3)), rng.normal(size=(5, 4, 3))
    want = np.array([[np.sqrt(np.sum((pred[i, h] - true[i, h]) ** 2)) for h in range(4)] for i in range(5)])
    got = m.rollout_errors(pred, true)
    assert got.shape == (5, 4)
    np.testing.assert_allclose(got, want, rtol=1e-12)
    np.testing.assert_allclose(m.rollout_errors(pred[..., :1], true[..., :1]), np.abs(pred[..., 0] - true[..., 0]))


@pytest.mark.parametrize("n", [5, 19, 50, 200])
@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.3])
def test_radii_are_columnwise_order_statistics(n, alpha):
    errors = np.random.default_rng(n).exponential(size=(n, 6)) * np.arange(1, 7)
    np.testing.assert_array_equal(m.conformal_radii(errors, alpha), kth_column_smallest(errors, alpha))
    np.testing.assert_array_equal(m.bonferroni_radii(errors, alpha), kth_column_smallest(errors, alpha / 6))
    assert np.all(m.bonferroni_radii(errors, alpha) >= m.conformal_radii(errors, alpha))


def test_coverage_bookkeeping():
    errors = np.array([[0.1, 0.5], [0.3, 0.1], [0.2, 0.9], [0.5, 0.5]])
    per_step, joint = m.coverage(errors, np.array([0.3, 0.5]))
    np.testing.assert_allclose(per_step, [0.75, 0.75])
    assert joint == pytest.approx(0.5), "joint coverage: every step of the trajectory must be covered"


def test_per_step_coverage_is_nominal_but_joint_is_not():
    pred, true = rollout_pool()
    errors = m.rollout_errors(pred, true)
    per_step, joint = split_coverages(errors, 0.1, m.conformal_radii)
    assert np.all(np.abs(per_step - 0.9) < 0.02), f"per-step coverage should be about 0.9 at every h, got {per_step}"
    assert joint < 0.8, f"per-step radii should NOT give 90% joint coverage here, got {joint:.3f}"
    radii = m.conformal_radii(errors[:1000], 0.1)
    assert np.all(np.diff(radii) > 0), f"errors compound, so radii must grow with the horizon: {radii}"


@pytest.mark.parametrize("independent", [False, True])
def test_bonferroni_gives_joint_coverage(independent):
    pred, true = rollout_pool(seed=2, independent=independent)
    errors = m.rollout_errors(pred, true)
    per_step_b, joint_b = split_coverages(errors, 0.1, m.bonferroni_radii)
    assert joint_b >= 0.89, f"Bonferroni joint coverage {joint_b:.3f} should be >= 0.9"
    assert np.all(per_step_b > 0.97), "Bonferroni radii over-cover every single step (alpha/H each)"
    if independent:
        _, joint = split_coverages(errors, 0.1, m.conformal_radii)
        assert abs(joint - 0.9**8) < 0.04, f"independent steps: joint coverage ~ 0.9^8 = 0.43, got {joint:.3f}"
