import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(prices):
    """Sort the whole basket again after every scan and leave out the cheapest third."""
    return [sum(sorted(prices[:n])[n // 3 :]) for n in range(1, len(prices) + 1)]


def check(prices):
    copy = list(prices)
    got = m.amounts_to_pay(prices)
    want = brute(copy)
    assert got == want, f"amounts_to_pay({copy}) returned {got!r}, expected {want!r}"
    assert prices == copy, f"amounts_to_pay changed its input {copy} to {prices}"


def test_examples():
    check([5, 8, 2, 1, 9, 4])
    check([4, 4, 4])
    check([7])
    check([])


def test_nothing_is_free_before_the_third_item():
    check([3, 1])
    check([3, 1, 2])


def test_a_free_item_has_to_be_paid_again():
    # the 6 is free after three items; the cheaper 2 takes its place, and with six items the 3 is free as well
    check([9, 6, 8, 2, 3, 7])
    check([9, 8, 7, 6, 5, 4, 3, 2, 1])


def test_a_paid_item_becomes_free():
    check([1, 2, 3, 4, 5, 6, 7, 8, 9])
    check([2, 5, 1, 50, 60, 70])


def test_equal_prices_and_zero():
    check([0, 0, 0, 0])
    check([5, 5, 3, 3, 3, 5, 5, 3, 5])
    check([0, 7, 0, 7, 0, 7])


def test_random_against_sorting_every_time():
    rng = random.Random(61)
    for _ in range(400):
        check([rng.randint(0, 9) for _ in range(rng.randint(1, 16))])


def test_large_basket():
    n = 60_000
    # rising prices 0, 1, 2, ...: after k items the prices 0 ... k // 3 - 1 are free
    start = time.perf_counter()
    got = m.amounts_to_pay(list(range(n)))
    elapsed = time.perf_counter() - start
    want = [k * (k - 1) // 2 - (k // 3) * (k // 3 - 1) // 2 for k in range(1, n + 1)]
    assert got == want, f"wrong amounts for the prices 0, 1, 2, ..., {n - 1}"
    assert elapsed < 1.5, f"took {elapsed:.2f} s for {n} items: each one should cost O(log n), not a new sort or a new sum"
