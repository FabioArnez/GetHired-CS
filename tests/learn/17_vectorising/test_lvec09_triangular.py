import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def cumulative(x, low, peak, high):
    """The area of the triangle to the left of x, for one number."""
    width = high - low
    if x <= low:
        return 0.0
    if x >= high:
        return 1.0
    if x < peak:
        return (x - low) ** 2 / (width * (peak - low))
    return 1 - (high - x) ** 2 / (width * (high - peak))


def by_halving(u, low, peak, high):
    """Find x with cumulative(x) = u by halving the interval, one number at a time."""
    a, b = low, high
    for _ in range(60):
        mid = (a + b) / 2
        if cumulative(mid, low, peak, high) < u:
            a = mid
        else:
            b = mid
    return (a + b) / 2


def check(u, low, peak, high):
    u = np.array(u, dtype=float)
    kept = u.copy()
    got = m.from_triangle(u, low, peak, high)
    want = np.array([by_halving(v, low, peak, high) for v in kept.tolist()])
    label = f"from_triangle({kept.tolist()}, low={low}, peak={peak}, high={high})"
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == want.shape, f"{label} has shape {got.shape}, expected {want.shape}"
    assert np.allclose(got, want, atol=1e-6), f"{label} returned {got.tolist()}, expected {want.tolist()}"
    assert np.array_equal(u, kept), f"{label} changed its input to {u.tolist()}"


def test_examples():
    got = m.from_triangle(np.array([0.0, 0.0625, 0.25, 0.8125]), low=1, peak=2, high=5)
    assert np.allclose(got, [1.0, 1.5, 2.0, 3.5]), f"the first example returned {got.tolist()}, expected [1.0, 1.5, 2.0, 3.5]"
    got = m.from_triangle(np.array([0.5]), low=0, peak=2, high=4)
    assert np.allclose(got, [2.0]), f"the second example returned {got.tolist()}, expected [2.0]"


def test_left_side_only():
    check([0.01, 0.1, 0.3, 0.55], low=0, peak=3, high=5)


def test_right_side_only():
    check([0.65, 0.7, 0.9, 0.99], low=0, peak=3, high=5)


def test_peak_at_an_end():
    check([0.0, 0.2, 0.5, 0.96], low=2, peak=2, high=7)
    check([0.0, 0.2, 0.5, 0.96], low=2, peak=7, high=7)


def test_side_is_chosen_with_u_not_with_the_peak():
    # all three times are above 1, so comparing u with `peak` would send every number to the left side
    check([0.1, 0.5, 0.9], low=10, peak=11, high=20)


def test_random_triangles():
    rng = np.random.default_rng(0)
    for _ in range(40):
        low, peak, high = np.sort(rng.uniform(-10, 10, size=3)).tolist()
        check(rng.random(int(rng.integers(1, 9))), low, peak, high)
