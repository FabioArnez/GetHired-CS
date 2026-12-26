import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(quotes, k):
    """Sort everything by price; `sorted` is stable, so equal prices stay in order of arrival."""
    return sorted(quotes, key=lambda quote: quote[1])[:k]


def check(quotes, k):
    got = m.lowest_prices(list(quotes), k)
    want = brute(quotes, k)
    assert got == want, f"lowest_prices({quotes}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([("Ada", 30), ("Bo", 20), ("Cy", 50), ("Di", 10)], 2)
    check([("Zed", 7), ("Amy", 7), ("Lu", 7)], 2)
    check([("Ada", 30), ("Bo", 20)], 5)


def test_best_first():
    check([("a", 5), ("b", 4), ("c", 3), ("d", 2), ("e", 1)], 3)
    check([("a", 1), ("b", 2), ("c", 3), ("d", 4), ("e", 5)], 3)
    check([("a", 9)], 1)


def test_equal_prices_go_by_arrival_not_by_name():
    # the names are in reverse alphabetical order, so comparing names would keep the wrong shops
    check([("Zoe", 4), ("Mia", 4), ("Abe", 4)], 1)
    check([("Zoe", 4), ("Mia", 4), ("Abe", 4)], 2)
    check([("Yan", 8), ("Zoe", 4), ("Mia", 4), ("Abe", 4), ("Bea", 2)], 3)


def test_the_same_shop_twice():
    check([("Ada", 5), ("Ada", 3), ("Ada", 5), ("Bo", 3)], 3)
    check([("Ada", 5), ("Ada", 5), ("Ada", 5)], 2)


def test_negative_and_zero_prices():
    check([("a", 0), ("b", -3), ("c", 2), ("d", -3)], 2)


def test_fewer_quotes_than_k():
    check([("a", 2), ("b", 1)], 10)
    check([("a", 2)], 1)
    check([], 3)
    check([("a", 2), ("b", 1), ("c", 3)], 3)


def test_random_against_sorting_everything():
    rng = random.Random(8)
    shops = ["zed", "amy", "lu", "bo", "kit"]
    for _ in range(400):
        quotes = [(rng.choice(shops), rng.randint(1, 6)) for _ in range(rng.randint(1, 12))]
        check(quotes, rng.randint(1, 5))


def test_large_feed_small_heap():
    rng = random.Random(9)
    n = 200_000
    quotes = [(f"s{n - i}", rng.randint(1, 5000)) for i in range(n)]  # later shops have smaller names
    start = time.perf_counter()
    got = m.lowest_prices(quotes, 10)
    elapsed = time.perf_counter() - start
    want = brute(quotes, 10)
    assert got == want, f"wrong result for {n} quotes and k = 10: expected {want[:3]} ..., got {got[:3] if isinstance(got, list) else got!r} ..."
    assert elapsed < 1.5, f"lowest_prices took {elapsed:.2f} s for {n} quotes, expected well under a second"
