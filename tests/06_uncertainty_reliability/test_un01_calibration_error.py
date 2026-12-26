import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def loop_reference(conf, correct, n_bins):
    """One boolean mask per bin: (lo, hi], and conf == 0 goes to the first bin."""
    conf = np.asarray(conf, dtype=float)
    correct = np.asarray(correct, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    acc, avg, cnt = [], [], []
    for b in range(n_bins):
        mask = (conf > edges[b]) & (conf <= edges[b + 1])
        if b == 0:
            mask |= conf == 0.0
        cnt.append(int(mask.sum()))
        acc.append(correct[mask].mean() if mask.any() else np.nan)
        avg.append(conf[mask].mean() if mask.any() else np.nan)
    acc, avg, cnt = np.array(acc), np.array(avg), np.array(cnt)
    keep = cnt > 0
    gaps = np.abs(acc[keep] - avg[keep])
    ece = float(np.sum(cnt[keep] / cnt.sum() * gaps))
    return acc, avg, cnt, ece, float(gaps.max())


def test_docstring_example():
    conf = np.array([0.9, 0.9, 0.6, 0.3])
    correct = np.array([True, False, True, False])
    acc, avg, cnt = m.reliability_bins(conf, correct, n_bins=2)
    np.testing.assert_allclose(acc, [0.0, 2 / 3])
    np.testing.assert_allclose(avg, [0.3, 0.8])
    np.testing.assert_array_equal(cnt, [1, 3])
    ece, mce = m.ece_mce(conf, correct, n_bins=2)
    assert isinstance(ece, float) and isinstance(mce, float), "return Python floats"
    np.testing.assert_allclose([ece, mce], [0.175, 0.3])


def test_bin_edge_convention():
    conf = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    _, _, cnt = m.reliability_bins(conf, np.ones(5, dtype=bool), n_bins=4)
    np.testing.assert_array_equal(
        cnt, [2, 1, 1, 1],
        err_msg="bins are (lo, hi]: 0 and 0.25 -> bin 0, 0.5 -> bin 1, 0.75 -> bin 2, 1.0 -> bin 3",
    )


@pytest.mark.parametrize("n_bins", [1, 5, 10, 15, 20])
def test_matches_loop_reference(n_bins):
    rng = np.random.default_rng(n_bins)
    conf = rng.beta(5, 2, size=1000)
    correct = rng.random(1000) < conf ** 1.5
    acc, avg, cnt = m.reliability_bins(conf, correct, n_bins)
    r_acc, r_avg, r_cnt, r_ece, r_mce = loop_reference(conf, correct, n_bins)
    assert acc.shape == avg.shape == cnt.shape == (n_bins,)
    np.testing.assert_array_equal(cnt, r_cnt)
    np.testing.assert_allclose(acc, r_acc, rtol=1e-12)
    np.testing.assert_allclose(avg, r_avg, rtol=1e-12)
    ece, mce = m.ece_mce(conf, correct, n_bins)
    np.testing.assert_allclose([ece, mce], [r_ece, r_mce], rtol=1e-12)


def test_empty_bins_are_nan_and_skipped():
    rng = np.random.default_rng(1)
    conf = rng.uniform(0.9, 1.0, size=200)  # only the last bin of 10 is used
    correct = rng.random(200) < 0.5
    acc, avg, cnt = m.reliability_bins(conf, correct, n_bins=10)
    assert np.all(cnt[:9] == 0) and cnt[9] == 200
    assert np.all(np.isnan(acc[:9])) and np.all(np.isnan(avg[:9])), "empty bins must hold nan"
    ece, mce = m.ece_mce(conf, correct, n_bins=10)
    assert np.isfinite(ece) and np.isfinite(mce), "empty bins must be skipped, not turn ECE into nan"
    np.testing.assert_allclose(ece, abs(correct.mean() - conf.mean()), rtol=1e-12)
    np.testing.assert_allclose(mce, ece, rtol=1e-12)


def test_calibrated_classifier_has_small_ece():
    # Labels drawn from the model's own probabilities: calibrated by construction.
    rng = np.random.default_rng(2)
    logits = 2.0 * rng.normal(size=(20000, 5))
    probs = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    labels = np.minimum((rng.random((20000, 1)) > probs.cumsum(1)).sum(1), 4)
    conf, correct = m.top_label(probs, labels)
    ece, mce = m.ece_mce(conf, correct, n_bins=15)
    assert ece < 0.02, f"a calibrated model should have ECE close to 0, got {ece:.4f}"
    assert mce >= ece


def test_overconfident_model_has_large_ece():
    rng = np.random.default_rng(3)
    conf = rng.uniform(0.7, 1.0, size=20000)
    correct = rng.random(20000) < conf - 0.25  # always 25 points less accurate than it claims
    ece, mce = m.ece_mce(conf, correct, n_bins=15)
    assert abs(ece - 0.25) < 0.02, f"expected ECE close to 0.25, got {ece:.4f}"
    assert 0.0 <= ece <= mce <= 1.0


def test_ece_is_biased_upwards_on_small_samples():
    # Same perfectly calibrated process: ECE on 100 samples is far from 0, on 50k it is close.
    rng = np.random.default_rng(4)

    def ece_of(n):
        conf = rng.uniform(0.0, 1.0, size=n)
        return m.ece_mce(conf, rng.random(n) < conf, n_bins=15)[0]

    small = np.mean([ece_of(100) for _ in range(50)])
    large = ece_of(50000)
    assert small > 0.05 > 0.015 > large, f"small-sample ECE {small:.3f}, large-sample ECE {large:.4f}"
