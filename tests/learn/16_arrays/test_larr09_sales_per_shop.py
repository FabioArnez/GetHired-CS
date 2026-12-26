import warnings

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(shop, units, price, n_shops):
    shop, units, price = np.array(shop, dtype=int), np.array(units, dtype=int), np.array(price, dtype=float)
    kept = [shop.copy(), units.copy(), price.copy()]
    money, sold = [0.0] * n_shops, [0] * n_shops
    for s, u, p in zip(shop.tolist(), units.tolist(), price.tolist()):
        money[s] += u * p
        sold[s] += u
    mean = [a / b if b else 0.0 for a, b in zip(money, sold)]
    label = f"sales_per_shop({shop.tolist()}, {units.tolist()}, {price.tolist()}, {n_shops})"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = m.sales_per_shop(shop, units, price, n_shops)
    assert isinstance(result, tuple) and len(result) == 2, f"{label} must return two arrays, it returned {result!r}"
    for name, got, want in zip(("money", "mean_price"), result, (money, mean)):
        assert np.shape(got) == (n_shops,), f"{label}: {name} has shape {np.shape(got)}, expected {(n_shops,)}"
        assert np.allclose(got, want), f"{label}: {name} is {np.asarray(got).tolist()}, expected {want}"
    assert not caught, f"{label} gave a warning: {caught[0].message}"
    for before, after in zip(kept, (shop, units, price)):
        assert np.array_equal(before, after), f"{label} changed one of its inputs to {after.tolist()}"


def test_example():
    check([2, 0, 2], [1, 4, 3], [10, 5, 6], 4)


def test_every_sale_counts():
    check([1, 1, 1, 1], [1, 2, 1, 5], [3, 3, 4, 1], 2)


def test_shops_without_sales():
    check([1], [2], [2.5], 5)
    check([], [], [], 3)


def test_the_mean_is_per_unit_not_per_sale():
    check([0, 0], [1, 9], [10, 0], 1)


def test_random_sales():
    rng = np.random.default_rng(0)
    for _ in range(100):
        sales, n_shops = int(rng.integers(1, 20)), int(rng.integers(1, 8))
        check(rng.integers(0, n_shops, sales), rng.integers(1, 6, sales), rng.integers(0, 20, sales) / 2, n_shops)
