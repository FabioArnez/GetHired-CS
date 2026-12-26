import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(prices):
    out = []
    for i, p in enumerate(prices):
        discount = 0
        for q in prices[i + 1 :]:
            if q <= p:
                discount = q
                break
        out.append(p - discount)
    return out


def check(prices):
    got = m.final_prices(list(prices))
    want = brute(prices)
    assert got == want, f"final_prices({prices}) returned {got!r}, expected {want!r}"


def test_examples():
    check([8, 4, 6, 2, 3])
    check([5, 5])
    check([1, 2, 3])


def test_an_equal_price_counts():
    check([5, 5])
    check([4, 4, 4])
    check([6, 9, 6, 7])


def test_the_first_cheaper_item_not_the_cheapest():
    # for the 9 the discount is 5 (the first price that is not higher), not 1
    check([9, 5, 1])
    check([7, 8, 6, 2])


def test_one_arrival_answers_several_items():
    check([3, 5, 7, 9, 2])
    check([4, 6, 8, 5, 1])


def test_nobody_gets_a_discount():
    check([1, 2, 3, 4])
    check([10])
    check([])  # an empty row, together with inputs that reach the missing lines


def test_the_input_is_not_changed():
    prices = [8, 4, 6, 2, 3]
    m.final_prices(prices)
    assert prices == [8, 4, 6, 2, 3], f"final_prices changed the list it was given: it is now {prices}"


def test_random_against_scanning_to_the_right():
    rng = random.Random(5)
    for _ in range(400):
        prices = [rng.randint(1, 9) for _ in range(rng.randint(1, 12))]
        check(prices)


def test_large_inputs_in_one_pass():
    n = 100_000
    rising = list(range(1, n + 1))  # nobody gets a discount, and every scan to the right would reach the end
    falling = list(range(n, 0, -1))  # everybody except the last item gets the next price as a discount
    start = time.perf_counter()
    got_rising = m.final_prices(rising)
    got_falling = m.final_prices(falling)
    elapsed = time.perf_counter() - start
    assert got_rising == rising, f"prices 1, 2, ..., {n} only rise: expected the same list back, got one that starts {got_rising[:4]!r}"
    # every item pays its price minus the next price, which is 1; the last item costs 1 and has no discount
    assert got_falling == [1] * n, f"prices {n}, ..., 2, 1: every customer pays 1; got a list that starts {got_falling[:4]!r}"
    assert elapsed < 1.0, f"final_prices took {elapsed:.2f} s on two lists of {n} prices; one pass takes well under a second"
