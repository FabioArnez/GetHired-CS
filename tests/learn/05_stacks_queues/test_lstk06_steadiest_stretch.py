import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(readings, k):
    return min(max(readings[i : i + k]) - min(readings[i : i + k]) for i in range(len(readings) - k + 1))


def check(readings, k):
    got = m.smallest_spread(list(readings), k)
    want = brute(readings, k)
    assert got == want, f"smallest_spread({readings}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([4, 9, 6, 7, 3, 8], 3)
    check([1, 5, 2, 8], 1)
    check([1, 5, 2, 8], 4)
    check([3, 3, 3], 2)


def test_single_reading():
    check([7], 1)


def test_the_steadiest_stretch_is_at_an_end():
    check([5, 5, 6, 1, 9, 2], 3)  # at the left end
    check([1, 9, 2, 8, 4, 4, 5], 3)  # at the right end


def test_readings_that_only_rise_or_only_fall():
    check([1, 2, 4, 7, 11], 2)
    check([20, 14, 9, 5, 2, 0], 3)


def test_negative_readings():
    check([-5, -1, -9, -3, -4], 2)
    check([-2, 3, -2, 3, 0, 1], 3)


def test_lowest_or_highest_leaves_the_window():
    # the 0 and the 9 are each inside only some of the windows
    check([0, 5, 5, 5, 9, 5, 5], 3)
    check([9, 4, 4, 0, 4, 4, 4], 4)


def test_random_against_max_and_min_of_every_stretch():
    rng = random.Random(17)
    for _ in range(400):
        readings = [rng.randint(-9, 9) for _ in range(rng.randint(1, 12))]
        check(readings, rng.randint(1, len(readings)))


def test_large_input_whatever_k_is():
    n = 100_000
    k = 40_000
    readings = [(i * 7919) % 10_007 for i in range(n)]  # scattered values between 0 and 10,006
    for i in range(30_000, 30_000 + k):
        readings[i] = 5_000 + i % 2  # one stretch of exactly k readings that are all 5,000 or 5,001
    start = time.perf_counter()
    got = m.smallest_spread(readings, k)
    elapsed = time.perf_counter() - start
    assert got == 1, f"one stretch of {k} readings holds only the values 5000 and 5001: expected a spread of 1, got {got!r}"
    assert elapsed < 1.5, f"smallest_spread took {elapsed:.2f} s on {n} readings with k = {k}; one pass takes well under a second"
