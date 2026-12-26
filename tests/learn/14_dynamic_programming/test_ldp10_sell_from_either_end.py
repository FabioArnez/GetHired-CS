import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(prices):
    """Try both ends at every sale: 2^n orders, fine for a short shelf."""

    def go(i, j, week):
        if i > j:
            return 0
        left = week * prices[i] + go(i + 1, j, week + 1)
        right = week * prices[j] + go(i, j - 1, week + 1)
        return max(left, right)

    return go(0, len(prices) - 1, 1)


def check(prices):
    got = m.best_sale(list(prices))
    want = brute(prices)
    assert got == want, f"best_sale({prices}) returned {got!r}, expected {want!r}"


def test_examples():
    assert m.best_sale([3, 1, 2]) == 13, "best_sale([3, 1, 2]) should be 13"
    assert m.best_sale([4, 1, 5, 3]) == 35, "best_sale([4, 1, 5, 3]) should be 35 (the cheaper end first gives 34)"
    assert m.best_sale([5, 5]) == 15, "best_sale([5, 5]) should be 15"


def test_one_cheese_and_none():
    assert m.best_sale([7]) == 7, "best_sale([7]) should be 7: one sale, in week 1"
    assert m.best_sale([]) == 0, "best_sale([]) should be 0"


def test_the_cheaper_end_first_is_not_always_best():
    check([4, 1, 5, 3])
    check([2, 3, 5, 1, 4])
    check([6, 1, 1, 9, 5])


def test_sorted_shelves():
    check([1, 2, 3, 4, 5])
    check([5, 4, 3, 2, 1])
    check([2, 2, 2, 2])


def test_does_not_change_the_list():
    prices = [4, 1, 5, 3]
    m.best_sale(prices)
    assert prices == [4, 1, 5, 3], f"best_sale must not change its argument, but the list is now {prices}"


def test_random_against_trying_every_order():
    rng = random.Random(10)
    for _ in range(300):
        prices = [rng.randint(1, 9) for _ in range(rng.randint(1, 9))]
        check(prices)


def test_long_shelf_needs_the_table():
    # 400 cheeses at the same price: every order earns 1 + 2 + ... + 400 times that price
    for n in range(391, 401) if langs.compiled() else [400]:  # ten shelves: one is over in no time
        got = m.best_sale([3] * n)
        want = 3 * n * (n + 1) // 2
        assert got == want, f"{n} cheeses at price 3: expected {want}, got {got!r}"
