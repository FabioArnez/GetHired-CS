import warnings

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def expected(rows):
    out = []
    for row in rows:
        low, high = min(row), max(row)
        out.append([(v - low) / (high - low) if high > low else 0.0 for v in row])
    return np.array(out, dtype=float)


def check(x):
    x = np.array(x)
    kept = x.copy()
    label = f"scale_rows({kept.tolist()})"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        got = m.scale_rows(x)
    want = expected(kept.tolist())
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == kept.shape, f"{label} has shape {got.shape}, expected {kept.shape}"
    assert np.allclose(got, want), f"{label} returned {got.tolist()}, expected {want.tolist()}"
    assert np.issubdtype(got.dtype, np.floating), f"{label} has dtype {got.dtype}, expected floats"
    assert not caught, f"{label} caused a warning: {caught[0].message}"
    assert np.array_equal(x, kept), f"{label} changed its input to {x.tolist()}"


def test_examples():
    check([[2, 4, 3], [10, 30, 50]])
    check([[7, 7, 7], [0, 1, 4]])


def test_as_many_rows_as_columns():
    # shapes of (3,) would fit here without an error, and use the numbers of the wrong rows
    check([[0, 5, 10], [100, 300, 200], [-1, 1, 0]])


def test_constant_rows_become_zeros():
    check([[0.0, 0.0], [-2.5, -2.5], [1.0, 3.0]])
    check([[4], [9], [0]])  # a single column: every row is constant


def test_negative_numbers():
    check([[-4, -2, -3, -4], [-1, 1, 0, 0]])


def test_random_arrays():
    rng = np.random.default_rng(4)
    for _ in range(60):
        shape = (int(rng.integers(1, 7)), int(rng.integers(1, 6)))
        check(rng.integers(-5, 6, size=shape))
        check(rng.normal(size=shape))
