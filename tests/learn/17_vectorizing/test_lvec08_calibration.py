import math

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(raw, target, gain, offset):
    n, d = raw.shape
    loss, g_gain, g_offset = 0.0, np.zeros(n), np.zeros(d)
    for i in range(n):
        for j in range(d):
            error = gain[i] * (raw[i, j] - offset[j]) - target[i, j]
            root = math.sqrt(error * error + 1)
            loss += root / (n * d)
            g_gain[i] += error / root / (n * d) * (raw[i, j] - offset[j])
            g_offset[j] -= error / root / (n * d) * gain[i]
    return loss, g_gain, g_offset


def check(raw, target, gain, offset):
    raw, target, gain, offset = (np.array(a, dtype=float) for a in (raw, target, gain, offset))
    kept = [a.copy() for a in (raw, target, gain, offset)]
    loss, g_gain, g_offset = m.calibration_gradients(raw, target, gain, offset)
    want_loss, want_gain, want_offset = reference(*kept)
    label = f"calibration_gradients with raw {raw.shape}, gain {kept[2].tolist()}, offset {kept[3].tolist()}"
    assert np.ndim(loss) == 0 and np.isclose(loss, want_loss), f"{label}: loss {loss}, expected {want_loss}"
    for name, got, want in (("gain", g_gain, want_gain), ("offset", g_offset, want_offset)):
        assert np.shape(got) == want.shape, f"{label}: the gradient for {name} has shape {np.shape(got)}, expected {want.shape}"
        assert np.allclose(got, want, atol=1e-12), f"{label}: gradient for {name} {np.asarray(got).tolist()}, expected {want.tolist()}"
    for before, after in zip(kept, (raw, target, gain, offset)):
        assert np.array_equal(before, after), f"{label}: an input array was changed"


def test_example():
    check([[2.5, 1, 3], [4.5, -1, 0.5]], [[2.25, 0, 5.25], [7.25, -4.75, 1]], [1.5, 2], [0.5, 1, 0])


def test_no_error_means_no_gradient():
    raw = np.array([[1.0, 2.0, 4.0], [3.0, 5.0, 7.0]])
    check(raw, raw, [1, 1], [0, 0, 0])


def test_as_many_sensors_as_channels():
    # with n = d a sum over the wrong axis has the right shape
    rng = np.random.default_rng(3)
    check(rng.normal(size=(4, 4)), rng.normal(size=(4, 4)), [1, 2, 3, 4], [0.5, -1, 2, 0])


def test_random_tables():
    rng = np.random.default_rng(0)
    for _ in range(40):
        n, d = rng.integers(1, 7), rng.integers(1, 6)
        check(rng.normal(size=(n, d)), 2 * rng.normal(size=(n, d)), rng.normal(size=n), rng.normal(size=d))


def test_agrees_with_a_measurement():
    # move gain and offset together along one random direction: the loss must change as the gradients say
    rng = np.random.default_rng(1)
    raw, target = rng.normal(size=(5, 3)), rng.normal(size=(5, 3))
    gain, offset = rng.normal(size=5), rng.normal(size=3)
    along_gain, along_offset, h = rng.normal(size=5), rng.normal(size=3), 1e-5
    _, g_gain, g_offset = m.calibration_gradients(raw, target, gain, offset)
    up, _, _ = m.calibration_gradients(raw, target, gain + h * along_gain, offset + h * along_offset)
    down, _, _ = m.calibration_gradients(raw, target, gain - h * along_gain, offset - h * along_offset)
    measured = (up - down) / (2 * h)
    derived = (g_gain * along_gain).sum() + (g_offset * along_offset).sum()
    assert abs(measured - derived) < 1e-7, f"moving along a random direction changes the loss by {measured} per unit, your gradients say {derived}"
