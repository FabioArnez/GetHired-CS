import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(x, pattern, tolerance):
    x, pattern = np.array(x), np.array(pattern)
    kept_x, kept_pattern = x.copy(), pattern.copy()
    got = m.find_pattern(x, pattern, tolerance)
    n, k = len(x), len(pattern)
    want = [i for i in range(n - k + 1) if all(abs(kept_x[i + j] - kept_pattern[j]) <= tolerance for j in range(k))]
    label = f"find_pattern({kept_x.tolist()}, {kept_pattern.tolist()}, {tolerance})"
    assert np.shape(got) == (len(want),), f"{label} has shape {np.shape(got)}, expected {(len(want),)}, the positions {want}"
    assert np.asarray(got).tolist() == want, f"{label} returned {np.asarray(got).tolist()}, expected {want}"
    assert np.array_equal(x, kept_x) and np.array_equal(pattern, kept_pattern), f"{label} changed one of its inputs"


def test_examples():
    check([1, 2, 1, 2, 1, 5], [1, 2, 1], 0)
    check([1.0, 2.1, 0.9, 5.0], [2.0, 1.0], 0.25)
    check([1, 2, 3], [3, 2], 0)
    check([1, 2], [1, 2, 3], 9)


def test_every_place_has_to_be_close():
    # the differences 3 and -3 cancel in a sum, and one of the three places is far off
    check([4, 1, 5, 1, 4, 5], [1, 4, 5], 0)


def test_the_last_window_counts():
    check([0, 0, 0, 7, 8], [7, 8], 0)


def test_empty_signal_and_pattern_as_long_as_the_signal():
    check(np.zeros(0), [1.0], 5)
    check([3, 1, 2], [3, 1, 2], 0)


def test_difference_equal_to_the_tolerance_counts():
    check([0.0, 0.5, 1.0, 1.5], [1.0], 0.5)


def test_random_signals():
    rng = np.random.default_rng(1)
    for _ in range(150):
        n, k = int(rng.integers(0, 25)), int(rng.integers(1, 5))
        check(rng.integers(0, 4, size=n), rng.integers(0, 4, size=k), int(rng.integers(0, 3)))
