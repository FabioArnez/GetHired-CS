from decimal import Decimal, localcontext

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(factors, days):
    # Decimal numbers have room for exponents that a float cannot hold, so the product can be formed as written
    out = []
    with localcontext() as ctx:
        ctx.prec = 40
        total = sum(Decimal(float(t)) for t in days)
        for row in factors:
            product = Decimal(1)
            for f in row:
                product *= Decimal(float(f))
            out.append(float(product ** (1 / total)))
    return np.array(out)


def check(factors, days, label=None):
    factors, days = np.array(factors, dtype=float), np.array(days, dtype=float)
    kept = factors.copy()
    label = label or f"average_daily_factor({factors.tolist()}, {days.tolist()})"
    got = m.average_daily_factor(factors, days)
    want = reference(kept, days)
    assert np.shape(got) == want.shape, f"{label} has shape {np.shape(got)}, expected {want.shape}"
    assert np.allclose(got, want, rtol=1e-9, atol=0), f"{label} returned {np.asarray(got).tolist()}, expected {want.tolist()}"
    assert np.array_equal(factors, kept), f"{label} changed its input"


def test_examples():
    check([[4, 2], [1, 1]], [2, 1])
    check([[0.01, 0.01, 0.01]], [1, 1, 1])


def test_product_too_small_for_a_float():
    check(np.full((1, 500), 0.001), np.ones(500), "average_daily_factor of 500 factors of 0.001, one day each,")


def test_product_too_large_for_a_float():
    check(np.full((2, 400), 1000.0), np.full(400, 2.0), "average_daily_factor of 2 rows of 400 factors of 1000, two days each,")


def test_one_period():
    check([[8.0], [0.125], [1.0]], [3])


def test_random_tables():
    rng = np.random.default_rng(0)
    for _ in range(30):
        n, k = rng.integers(1, 6), rng.integers(1, 9)
        check(np.round(rng.uniform(0.1, 5, size=(n, k)), 2), rng.integers(1, 6, size=k))
