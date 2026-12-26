import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(prices):
    out = []
    for j, p in enumerate(prices):
        i = j
        while i >= 0 and prices[i] <= p:
            i -= 1
        out.append(j - i)
    return out


def check(prices):
    got = m.price_spans(list(prices))
    want = brute(prices)
    assert got == want, f"price_spans({prices}) returned {got!r}, expected {want!r}"


def test_examples():
    check([7, 3, 4, 4, 2, 5, 9])
    check([5, 4, 3])
    check([2, 2, 2])
    check([])


def test_single_day():
    check([8])


def test_equal_prices_do_not_stop_the_count():
    check([3, 3])
    check([6, 2, 2, 2])
    check([4, 1, 4, 1, 4])


def test_a_higher_price_stops_the_count():
    check([9, 1, 2, 3])
    check([5, 9, 1, 2, 8])


def test_no_earlier_price_is_higher():
    # the span reaches back to day 0
    check([1, 2, 3, 4])
    check([2, 1, 3])


def test_random_against_going_back_day_by_day():
    rng = random.Random(9)
    for _ in range(400):
        prices = [rng.randint(1, 8) for _ in range(rng.randint(1, 12))]
        check(prices)


def test_large_inputs_in_one_pass():
    n = 100_000
    rising = list(range(1, n + 1))  # going back day by day would reach day 0 every time
    equal = [7] * n
    start = time.perf_counter()
    got_rising = m.price_spans(rising)
    got_equal = m.price_spans(equal)
    elapsed = time.perf_counter() - start
    want = list(range(1, n + 1))
    assert got_rising == want, f"prices 1, 2, ..., {n}: the span of day j is j + 1; got a list that starts {got_rising[:4]!r}"
    assert got_equal == want, f"{n} equal prices: the span of day j is j + 1; got a list that starts {got_equal[:4]!r}"
    assert elapsed < 1.0, f"price_spans took {elapsed:.2f} s on two lists of {n} prices; one pass takes well under a second"
