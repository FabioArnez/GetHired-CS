import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(readings, low, high, fallback):
    readings, low, high, fallback = (np.array(a, dtype=float) for a in (readings, low, high, fallback))
    kept = readings.copy()
    times, sensors = readings.shape
    want = kept.copy()
    count = [0] * sensors
    for t in range(times):
        for s in range(sensors):
            if kept[t, s] < low[s] or kept[t, s] > high[s]:
                want[t, s] = fallback[s]
                count[s] += 1
    result = m.repair(readings, low, high, fallback)
    label = f"repair({kept.tolist()}, low={low.tolist()}, high={high.tolist()}, fallback={fallback.tolist()})"
    assert isinstance(result, tuple) and len(result) == 2, f"{label} must return two arrays, it returned {result!r}"
    got, replaced = result
    assert np.shape(got) == want.shape, f"{label}: the readings have shape {np.shape(got)}, expected {want.shape}"
    assert np.array_equal(got, want), f"{label}: the readings are {got.tolist()}, expected {want.tolist()}"
    assert np.shape(replaced) == (sensors,), f"{label}: the counts have shape {np.shape(replaced)}, expected {(sensors,)}"
    assert np.asarray(replaced).tolist() == count, f"{label}: the counts are {np.asarray(replaced).tolist()}, expected {count}"
    assert np.array_equal(readings, kept), f"{label} changed its input to {readings.tolist()}"
    assert not np.shares_memory(got, readings), f"{label} returned a view of its input, expected a new array"


def test_example():
    check([[5, 70], [-1, 50], [9, 101]], [0, 40], [8, 100], [4, 60])


def test_the_limits_themselves_are_allowed():
    check([[0, 8, 4], [-1, 9, 4]], [0, 0, 5], [8, 8, 6], [1, 2, 3])


def test_as_many_times_as_sensors():
    # a square table: limits applied to the rows instead of the columns would not raise an error
    check([[1, 20, 300], [2, 10, 200], [99, 99, 99]], [0, 10, 100], [5, 25, 400], [-1, -2, -3])


def test_nothing_to_replace_still_gives_a_new_array():
    check([[1, 2], [3, 4], [5, 6]], [0, 0], [9, 9], [7, 7])


def test_random_tables():
    rng = np.random.default_rng(0)
    for _ in range(100):
        times, sensors = int(rng.integers(1, 7)), int(rng.integers(1, 6))
        low = rng.integers(-5, 3, size=sensors)
        high = low + rng.integers(0, 6, size=sensors)
        check(rng.integers(-9, 10, size=(times, sensors)), low, high, rng.integers(50, 60, size=sensors))
