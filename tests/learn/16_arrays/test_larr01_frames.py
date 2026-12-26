import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(signal, size):
    signal = np.array(signal)
    kept = signal.copy()
    got = m.cut_frames(signal, size)
    count = len(signal) // size
    want = np.array([[signal[f * size + i] for i in range(size)] for f in range(count)]).reshape(count, size)
    label = f"cut_frames({kept.tolist()}, {size})"
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == want.shape, f"{label} has shape {got.shape}, expected {want.shape}"
    assert np.array_equal(got, want), f"{label} returned {got.tolist()}, expected {want.tolist()}"
    assert np.array_equal(signal, kept), f"{label} changed its input to {signal.tolist()}"


def test_examples():
    check([1, 2, 3, 4, 5, 6, 7], 3)
    check([1, 2, 3, 4], 2)


def test_signal_shorter_than_a_frame():
    check([1, 2], 5)


def test_frames_of_one():
    check([3, 1, 2], 1)


def test_random_lengths():
    rng = np.random.default_rng(0)
    for _ in range(100):
        check(rng.integers(-9, 10, size=rng.integers(1, 30)), int(rng.integers(1, 8)))


def test_keeps_the_dtype():
    got = m.cut_frames(np.array([0.5, 1.5, 2.5]), 2)
    assert got.dtype == np.float64, f"a float signal gave frames of dtype {got.dtype}"
