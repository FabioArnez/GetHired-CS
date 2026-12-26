import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(free_a, free_b, d):
    """Try every starting minute, earliest first."""
    if not free_a or not free_b:
        return None
    last = max(free_a[-1][1], free_b[-1][1])
    for begin in range(0, last - d + 1):
        fits_a = any(start <= begin and begin + d <= end for start, end in free_a)
        fits_b = any(start <= begin and begin + d <= end for start, end in free_b)
        if fits_a and fits_b:
            return [begin, begin + d]
    return None


def check(free_a, free_b, d):
    got = m.first_common_slot(copy.deepcopy(free_a), copy.deepcopy(free_b), d)
    want = brute(free_a, free_b, d)
    assert got == want, f"first_common_slot({free_a}, {free_b}, {d}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[10, 50], [60, 120]], [[0, 15], [60, 70]], 8)
    check([[10, 50], [60, 120]], [[0, 15], [60, 70]], 5)
    check([[10, 50], [60, 120]], [[0, 15], [60, 70]], 12)
    check([[0, 100]], [[0, 3], [10, 14], [50, 70]], 10)
    check([[10, 20]], [[20, 30]], 1)


def test_an_empty_list():
    check([], [[0, 30]], 10)
    check([[0, 30]], [], 10)
    check([[0, 30]], [[5, 40]], 10)


def test_the_common_time_is_exactly_long_enough():
    check([[10, 20]], [[10, 20]], 10)
    check([[0, 15]], [[5, 40]], 10)
    check([[0, 15]], [[5, 40]], 11)


def test_slots_that_only_touch_share_nothing():
    check([[10, 20]], [[20, 30]], 1)
    check([[20, 30], [40, 50]], [[10, 20], [30, 40]], 1)
    check([[20, 30], [40, 50]], [[10, 20], [30, 41]], 1)


def test_one_long_slot_meets_several_short_ones():
    # dropping both slots after a look would throw the long slot away
    check([[0, 100]], [[0, 3], [10, 14], [50, 70]], 10)
    check([[0, 3], [10, 14], [50, 70]], [[0, 100]], 10)
    check([[0, 40], [45, 90]], [[5, 8], [30, 50], [60, 100]], 12)


def test_the_earliest_of_several():
    check([[0, 20], [30, 60]], [[5, 18], [35, 70]], 10)
    check([[0, 20], [30, 60]], [[5, 14], [35, 70]], 10)


def test_inputs_are_not_changed():
    free_a, free_b = [[10, 50], [60, 120]], [[0, 15], [60, 70]]
    before_a, before_b = copy.deepcopy(free_a), copy.deepcopy(free_b)
    got = m.first_common_slot(free_a, free_b, 8)
    want = brute(before_a, before_b, 8)
    assert got == want, f"first_common_slot({before_a}, {before_b}, 8) returned {got!r}, expected {want!r}"
    assert free_a == before_a and free_b == before_b, (
        f"the lists were changed: they were {before_a} and {before_b}, and are now {free_a} and {free_b}"
    )


def random_slots(rng):
    """A sorted list of slots in which every slot starts after the slot before it has ended."""
    slots = []
    t = rng.randint(0, 4)
    for _ in range(rng.randint(0, 5)):
        end = t + rng.randint(1, 8)
        slots.append([t, end])
        t = end + rng.randint(1, 5)
    return slots


def test_random_against_every_starting_minute():
    rng = random.Random(41)
    for _ in range(500):
        check(random_slots(rng), random_slots(rng), rng.randint(1, 6))


def test_long_lists_in_one_walk():
    # 40,000 slots each; the only common time comes at the very end. Comparing all pairs is 1.6 * 10^9 looks.
    n = 40_000
    free_a = [[10 * k, 10 * k + 4] for k in range(n)]
    free_b = [[10 * k + 5, 10 * k + 9] for k in range(n)]
    free_a.append([10 * n, 10 * n + 50])
    free_b.append([10 * n + 20, 10 * n + 60])
    got = m.first_common_slot(free_a, free_b, 5)
    want = [10 * n + 20, 10 * n + 25]
    assert got == want, f"two lists of {n + 1} slots whose only common time is at the end: expected {want}, got {got!r}"
