import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(x, size, step):
    x = np.array(x)
    kept = x.copy()
    got = m.window_ranges(x, size, step)
    want = [max(kept[i : i + size]) - min(kept[i : i + size]) for i in range(0, len(kept) - size + 1, step)]
    label = f"window_ranges({kept.tolist()}, size={size}, step={step})"
    assert np.shape(got) == (len(want),), f"{label} has shape {np.shape(got)}, expected {(len(want),)}"
    assert np.allclose(got, want), f"{label} returned {np.asarray(got).tolist()}, expected {np.array(want).tolist()}"
    assert np.array_equal(x, kept), f"{label} changed its input to {x.tolist()}"


def test_examples():
    check([4, 1, 3, 8, 7, 7], 3, 1)
    check([4, 1, 3, 8, 7, 7], 3, 2)
    check([5, 2], 2, 4)


def test_window_as_long_as_the_signal():
    check([3, -2, 9, 4], 4, 1)


def test_windows_of_one_number():
    check([3, -2, 9, 4], 1, 1)


def test_step_larger_than_the_window():
    check([9, 1, 0, 0, 5, 2, 0, 0, 7, 7], 2, 4)


def test_random_signals():
    rng = np.random.default_rng(0)
    for _ in range(100):
        n = int(rng.integers(1, 20))
        check(rng.integers(-20, 21, size=n) / 2, int(rng.integers(1, n + 1)), int(rng.integers(1, 6)))
