import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

DAY = 24 * 60


def check(departures, arrivals):
    departures, arrivals = np.array(departures), np.array(arrivals)
    kept = departures.copy(), arrivals.copy()
    got = m.minutes_between(departures, arrivals)
    want = [[a - d if a >= d else a - d + DAY for a in kept[1].tolist()] for d in kept[0].tolist()]
    label = f"minutes_between({kept[0].tolist()}, {kept[1].tolist()})"
    shape = (len(departures), len(arrivals))
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == shape, f"{label} has shape {got.shape}, expected {shape}"
    assert got.tolist() == want, f"{label} returned {got.tolist()}, expected {want}"
    assert np.array_equal(departures, kept[0]), f"{label} changed `departures` to {departures.tolist()}"
    assert np.array_equal(arrivals, kept[1]), f"{label} changed `arrivals` to {arrivals.tolist()}"


def test_example():
    check([600, 1430], [630, 10, 1435])


def test_as_many_departures_as_arrivals():
    # without a new axis the shapes (3,) and (3,) fit as well, and give 3 numbers in place of 9
    check([100, 200, 300], [150, 250, 350])


def test_one_of_each():
    check([480], [480])
    check([480], [479])
    check([0, 700, 1439], [5])
    check([5], [0, 700, 1439])


def test_random_timetables():
    rng = np.random.default_rng(5)
    for _ in range(60):
        n, k = rng.integers(1, 8, size=2)
        check(rng.integers(0, DAY, size=n), rng.integers(0, DAY, size=k))
