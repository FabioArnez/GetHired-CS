import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(quantities, prices, visits):
    customers, products = quantities.shape
    shops = prices.shape[0]
    out = np.zeros(shops)
    for s in range(shops):
        for c in range(customers):
            basket = sum(quantities[c, p] * prices[s, p] for p in range(products))
            out[s] += visits[c, s] * basket
    return out


def check(quantities, prices, visits):
    quantities, prices, visits = np.array(quantities), np.array(prices), np.array(visits)
    got = m.shop_takings(quantities.copy(), prices.copy(), visits.copy())
    want = reference(quantities, prices, visits)
    shapes = f"quantities {quantities.shape}, prices {prices.shape}, visits {visits.shape}"
    assert np.shape(got) == want.shape, f"{shapes}: the result has shape {np.shape(got)}, expected {want.shape}"
    assert np.allclose(got, want), (
        f"quantities={quantities.tolist()}, prices={prices.tolist()}, visits={visits.tolist()}: "
        f"returned {np.asarray(got).tolist()}, expected {want.tolist()}"
    )


def test_example():
    check([[2, 1, 0], [0, 1, 3]], [[1, 5, 2]], [[1], [2]])


def test_two_shops():
    check([[2, 1, 0], [0, 1, 3], [1, 1, 1], [4, 0, 0]], [[1, 5, 2], [2, 3, 1]], [[1, 0], [2, 1], [0, 3], [1, 1]])


def test_one_of_everything():
    check([[3]], [[4]], [[5]])


def test_as_many_shops_as_products():
    # quantities @ prices runs here without an error and gives wrong numbers
    check([[1, 2], [3, 4], [5, 6]], [[1, 10], [100, 1000]], [[1, 0], [0, 1], [1, 1]])


def test_random_tables():
    rng = np.random.default_rng(0)
    for _ in range(60):
        customers, products, shops = rng.integers(1, 7, size=3)
        check(
            rng.integers(0, 6, size=(customers, products)),
            rng.integers(1, 20, size=(shops, products)) / 2,
            rng.integers(0, 4, size=(customers, shops)),
        )
