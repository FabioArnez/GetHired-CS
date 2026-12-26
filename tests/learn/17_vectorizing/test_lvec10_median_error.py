import statistics

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(values, positions):
    medians = [statistics.median([values[i] for i in row]) for row in positions]
    return statistics.median(values), statistics.stdev(medians)


def check(values, positions):
    values, positions = np.array(values, dtype=float), np.array(positions)
    kept = values.copy()
    got = m.median_with_error(values, positions)
    want = reference(kept.tolist(), positions.tolist())
    label = f"median_with_error(values={kept.tolist()}, positions of shape {positions.shape})"
    assert isinstance(got, tuple) and len(got) == 2, f"{label} returned {got!r}, expected a pair (median, standard error)"
    assert np.ndim(got[0]) == 0 and np.ndim(got[1]) == 0, f"{label} returned {got!r}, expected two single numbers"
    assert np.isclose(got[0], want[0]), f"{label}: the median is {got[0]}, expected {want[0]}"
    assert np.isclose(got[1], want[1]), f"{label}: the standard error is {got[1]}, expected {want[1]}"
    assert np.array_equal(values, kept), f"{label} changed `values` to {values.tolist()}"


def test_example():
    values = np.array([4.0, 8.0, 20.0])
    positions = np.array([[0, 0, 1], [0, 2, 0], [1, 0, 0], [2, 1, 0]])
    got = m.median_with_error(values, positions)
    assert np.allclose(got, (8.0, 2.0)), f"the example returned {got}, expected (8.0, 2.0)"


def test_even_number_of_values():
    check([1, 2, 4, 9], [[0, 1, 2, 3], [0, 0, 3, 3], [2, 2, 2, 1]])


def test_imitations_that_all_agree_have_no_error():
    check([5, 1, 3], [[0, 1, 2], [2, 1, 0], [1, 2, 0]])


def test_reports_the_median_of_the_measurements():
    # every imitation has the median 1, but the measurements themselves have the median 3
    check([1, 3, 5], [[0, 0, 0], [0, 1, 0]])


def test_number_of_imitations_does_not_shrink_the_error():
    # the same two imitations over and over: the error stays near 2 however many there are
    check([0, 2, 4], [[0, 0, 0], [2, 2, 2]] * 50)


def test_random_measurements():
    rng = np.random.default_rng(0)
    for _ in range(60):
        n, repeats = int(rng.integers(1, 9)), int(rng.integers(2, 12))
        check(rng.integers(-20, 21, size=n), rng.integers(0, n, size=(repeats, n)))
