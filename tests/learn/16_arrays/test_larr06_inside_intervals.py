import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(numbers, intervals):
    numbers, intervals = np.array(numbers), np.array(intervals).reshape(-1, 2)
    kept = numbers.copy(), intervals.copy()
    result = m.find_inside(numbers, intervals)
    label = f"find_inside({kept[0].tolist()}, {kept[1].tolist()})"
    assert isinstance(result, tuple) and len(result) == 2, f"{label} must return (inside, count), got {result!r}"
    inside, count = result
    shape = (len(numbers), len(intervals))
    want = [[start <= v < end for start, end in kept[1].tolist()] for v in kept[0].tolist()]
    want_count = [sum(row) for row in want]
    assert inside.shape == shape, f"{label}: inside has shape {inside.shape}, expected {shape}"
    assert count.shape == shape[:1], f"{label}: count has shape {count.shape}, expected {shape[:1]}"
    assert inside.dtype == bool, f"{label}: inside has dtype {inside.dtype}, expected bool"
    assert np.issubdtype(count.dtype, np.integer), f"{label}: count has dtype {count.dtype}, expected integers"
    assert inside.tolist() == want, f"{label}: inside {inside.tolist()}, expected {want}"
    assert count.tolist() == want_count, f"{label}: count {count.tolist()}, expected {want_count}"
    assert np.array_equal(numbers, kept[0]), f"{label} changed `numbers` to {numbers.tolist()}"
    assert np.array_equal(intervals, kept[1]), f"{label} changed `intervals` to {intervals.tolist()}"


def test_example():
    check([2, 5, 7, 20], [[0, 5], [1, 8], [5, 6]])


def test_the_start_belongs_and_the_end_does_not():
    check([3, 4, 5], [[3, 5], [4, 4]])


def test_as_many_numbers_as_intervals():
    # with (3, 3) a swapped table has the right shape and the wrong contents
    check([1, 6, 11], [[0, 100], [5, 8], [10, 12]])


def test_two_intervals():
    # with m = 2 a mix-up of rows and columns of `intervals` has the right shape as well
    check([1, 2, 3, 4, 5], [[2, 4], [3, 9]])


def test_nothing_to_compare():
    check(np.array([1.0, 2.0, 3.0, 4.0]), np.zeros((0, 2)))
    check(np.zeros(0), np.array([[1.0, 2.0], [0.0, 5.0], [3.0, 4.0]]))


def test_random_intervals():
    rng = np.random.default_rng(6)
    for _ in range(80):
        n, k = rng.integers(1, 9, size=2)
        start = rng.integers(-10, 10, size=k)
        intervals = np.stack([start, start + rng.integers(0, 8, size=k)], axis=1)
        check(rng.integers(-12, 18, size=n), intervals)
        check(rng.normal(scale=8, size=n), intervals + 0.5)
