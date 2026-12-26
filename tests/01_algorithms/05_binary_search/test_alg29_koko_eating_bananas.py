import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def hours(piles, k):
    return sum((p + k - 1) // k for p in piles)


def brute_force(piles, h):
    k = 1
    while hours(piles, k) > h:
        k += 1
    return k


def check(piles, h):
    got = m.min_eating_speed(list(piles), h)
    want = brute_force(piles, h)
    assert got == want, (
        f"min_eating_speed({piles}, {h}) = {got}, expected {want} "
        f"(hours needed at {got}: {hours(piles, got) if got >= 1 else 'n/a'})"
    )


def test_examples():
    assert m.min_eating_speed([3, 6, 7, 11], 8) == 4
    assert m.min_eating_speed([30, 11, 23, 4, 20], 5) == 30
    assert m.min_eating_speed([30, 11, 23, 4, 20], 6) == 23
    assert m.min_eating_speed([10], 3) == 4


def test_extremes():
    check([5], 1)  # one hour: eat the whole pile
    check([5], 5)  # one banana per hour is enough
    check([5], 100)  # plenty of time: speed 1, never 0
    check([1, 1, 1, 1], 4)
    check([9, 9, 9], 3)  # h == len(piles): k = max(piles)


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        piles = [rng.randint(1, 40) for _ in range(rng.randint(1, 6))]
        h = rng.randint(len(piles), 3 * sum(piles))
        check(piles, h)


def test_large_inputs_need_binary_search():
    # Trying speeds one by one - upwards from 1 (or from ceil(sum / h)), or downwards from
    # max(piles) - takes millions of steps on one of these two inputs (a few seconds), so it fails
    # here before the random inputs below, where it would never finish.
    start = time.perf_counter()
    fast = m.min_eating_speed([5_000_000] + [1] * 9, 10)  # the big pile gets a single hour
    slow = m.min_eating_speed([5_000_000] * 10, 25_000_000)  # 2 500 000 hours per pile
    elapsed = time.perf_counter() - start
    assert fast == 5_000_000, f"min_eating_speed([5e6] + [1] * 9, 10) = {fast}, expected 5000000"
    assert slow == 2, f"min_eating_speed([5e6] * 10, 25_000_000) = {slow}, expected 2"
    assert elapsed < 0.5, f"took {elapsed:.2f} s: expected O(n log max(piles)) with a binary search on k"

    rng = random.Random(2)
    piles = [rng.randint(1, 10**9) for _ in range(10_000)]
    for h in [10_000, 25_000, 10**6, 10**9]:
        k = m.min_eating_speed(piles, h)
        assert k >= 1 and hours(piles, k) <= h, f"10 000 random piles, h = {h}: speed {k} is too slow"
        assert k == 1 or hours(piles, k - 1) > h, f"10 000 random piles, h = {h}: speed {k - 1} also works"
