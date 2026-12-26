import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(own, after, b):
    own, after, b = np.array(own), np.array(after), np.array(b)
    kept = b.copy()
    n = len(own)
    full = np.zeros((n, n))
    for i in range(n):
        full[i, i] = own[i]
        if i + 1 < n:
            full[i, i + 1] = after[i]
    want = np.linalg.solve(full, b)
    got = m.solve_chain(own, after, b)
    label = f"solve_chain(own={own.tolist()}, after={after.tolist()}, b={kept.tolist()})"
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == want.shape, f"{label} has shape {got.shape}, expected {want.shape}"
    assert np.allclose(got, want), f"{label} returned {got.tolist()}, expected {want.tolist()}"
    assert np.array_equal(b, kept), f"{label} changed `b` to {b.tolist()}"


def test_example():
    check([2, 1, 4], [1, 3], [8, 11, 12])


def test_one_equation():
    check([5], [], [10])


def test_two_equations_with_a_negative_number():
    check([2, -4], [3], [1, 8])


def test_random_chains():
    rng = np.random.default_rng(0)
    for _ in range(100):
        n = int(rng.integers(1, 9))
        own = rng.integers(1, 5, size=n) * rng.choice([-1, 1], size=n)
        check(own, rng.integers(-3, 4, size=n - 1), rng.integers(-9, 10, size=n))


def test_long_chain_without_building_the_matrix():
    # the full matrix would have 50,000 * 50,000 entries
    rng = np.random.default_rng(1)
    n = 50_000
    own, after, x = rng.uniform(2, 3, size=n), rng.uniform(-1, 1, size=n - 1), rng.uniform(-5, 5, size=n)
    b = own * x
    b[:-1] += after * x[1:]
    got = m.solve_chain(own, after, b)
    assert got.shape == (n,), f"a chain of {n} equations gave shape {got.shape}, expected {(n,)}"
    worst = int(np.abs(got - x).argmax())
    assert np.allclose(got, x), f"in a chain of {n} equations, x[{worst}] is {got[worst]}, expected {x[worst]}"
