import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(prices, k):
    return sum(min(prices[max(0, j - k + 1) : j + 1]) for j in range(len(prices)))


def check(prices, k):
    got = m.total_cost(list(prices), k)
    want = brute(prices, k)
    assert got == want, f"total_cost({prices}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([5, 3, 4, 6, 7, 2], 3)
    check([5, 3, 4, 6, 7, 2], 1)
    check([4, 4, 4], 2)


def test_a_low_price_expires():
    # the 1 is valid on days 0, 1 and 2 only
    check([1, 9, 8, 7, 6], 3)
    check([2, 5, 5, 5, 5, 5], 2)


def test_a_new_low_price_replaces_the_candidates():
    check([6, 7, 8, 1, 9, 9], 3)
    check([9, 8, 7, 6, 5], 4)


def test_window_longer_than_the_list():
    # every price stays valid until the end
    check([4, 2, 7, 1, 3], 10)
    check([3], 5)
    check([], 3)  # no days at all, together with inputs that reach the missing lines


def test_equal_prices():
    check([3, 3, 3, 3], 2)
    check([5, 2, 2, 6, 6, 6, 2], 3)


def test_random_against_min_of_the_last_k():
    rng = random.Random(13)
    for _ in range(400):
        prices = [rng.randint(1, 9) for _ in range(rng.randint(1, 12))]
        check(prices, rng.randint(1, 6))


def test_large_input_whatever_k_is():
    n = 100_000
    k = 50_000
    rng = random.Random(2)
    prices = [rng.randint(1, 1000) for _ in range(n)]
    prices[0] = 0  # the lowest price of all: it is paid on the first k days, and then it expires
    start = time.perf_counter()
    got = m.total_cost(prices, k)
    elapsed = time.perf_counter() - start
    first_k_days = m.total_cost(prices[:k], k)
    assert first_k_days == 0, f"with a price of 0 on day 0 and k = {k}, the first {k} days cost nothing: got {first_k_days!r}"
    assert got > 0, f"after day {k - 1} the price of day 0 has expired, so the total must be above 0: got {got!r}"
    rising = list(range(1, n + 1))  # the lowest valid price on day j is the price of day max(0, j - k + 1)
    want = sum(max(0, j - k + 1) + 1 for j in range(n))
    got_rising = m.total_cost(rising, k)
    assert got_rising == want, f"prices 1, 2, ..., {n} with k = {k}: expected {want}, got {got_rising!r}"
    assert elapsed < 1.0, f"total_cost took {elapsed:.2f} s on {n} prices with k = {k}; one pass takes well under a second"
