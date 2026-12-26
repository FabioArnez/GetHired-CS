import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(prices):
    best = 0
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            best = max(best, prices[j] - prices[i])
    return best


def check(prices):
    got = m.max_profit(list(prices))
    want = brute_force(prices)
    assert got == want, f"max_profit({prices}) = {got}, expected {want}"


def test_examples():
    assert m.max_profit([7, 1, 5, 3, 6, 4]) == 5
    assert m.max_profit([7, 6, 4, 3, 1]) == 0
    assert m.max_profit([2, 4, 1]) == 2


def test_empty_and_single_day():
    assert m.max_profit([]) == 0, "no days: no trade, profit 0"
    assert m.max_profit([5]) == 0, "one day: you cannot sell after buying, profit 0"


def test_small_cases():
    check([1, 2])
    check([2, 1])
    check([5, 5, 5])
    check([0, 0, 10])


def test_time_order_matters():
    # max(prices) - min(prices) would give 7 here, but the 1 comes after the 8.
    check([3, 8, 1, 4])
    check([9, 1, 3, 10, 0, 2])


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 25)
        check([rng.randint(0, 30) for _ in range(n)])


def test_large_input_is_linear_time():
    # Doubling sizes: one pass handles all of them in a few ms. The O(n^2) pair loop exceeds the 1 s
    # budget after a few doublings, so the test fails quickly instead of hanging.
    start = time.perf_counter()
    for n in (1_000, 2_000, 4_000, 8_000, 16_000, 32_000):
        prices = list(range(n, 0, -1)) + [n + 5]  # falls all the way down to 1, then one spike
        got = m.max_profit(prices)
        assert got == n + 4, f"max_profit(falling prices {n}..1, then {n + 5}) = {got}, expected {n + 4}"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"{elapsed:.2f} s spent by n = {n + 1}: expected a single O(n) pass"
