import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(v, directions):
    part = [0.0] * len(v)
    for d in directions:
        amount = sum(a * b for a, b in zip(d, v)) / sum(a * a for a in d)
        part = [p + amount * a for p, a in zip(part, d)]
    return np.array(part), np.array([a - p for a, p in zip(v, part)])


def check(v, directions):
    v, directions = np.array(v, dtype=float), np.array(directions, dtype=float)
    kept = v.copy()
    label = f"split(v={kept.round(3).tolist()}, directions={directions.round(3).tolist()})"
    got = m.split(v, directions)
    assert isinstance(got, tuple) and len(got) == 2, f"{label} returned {type(got).__name__}, expected a pair (part, rest)"
    for name, have, want in zip(("part", "rest"), got, reference(kept.tolist(), directions.tolist())):
        assert np.shape(have) == want.shape, f"{label}: {name} has shape {np.shape(have)}, expected {want.shape}"
        assert np.allclose(have, want), f"{label}: {name} is {np.round(have, 3).tolist()}, expected {want.round(3).tolist()}"
    assert np.array_equal(v, kept), f"{label} changed v to {v.tolist()}"


def perpendicular(rng, k, n):
    """k perpendicular rows with n numbers each, with lengths between 0.5 and 4."""
    q, _ = np.linalg.qr(rng.standard_normal((n, n)))
    return q[:, :k].T * rng.uniform(0.5, 4, size=(k, 1))


def test_examples():
    check([6, 3, 3], [[1, 2, 2], [2, -2, 1]])
    check([3, 4], [[2, 0]])


def test_length_of_a_direction_does_not_matter():
    check([3, 4, 5], [[0, 10, 0]])
    check([3, 4, 5], [[0, 0.1, 0]])


def test_no_directions():
    check([1, 2, 3], np.zeros((0, 3)))


def test_directions_that_explain_everything():
    check([1, -2], [[3, 3], [1, -1]])


def test_random_vectors():
    rng = np.random.default_rng(0)
    for _ in range(60):
        n = int(rng.integers(1, 8))
        k = int(rng.integers(0, n + 1))
        check(rng.uniform(-5, 5, size=n), perpendicular(rng, k, n))
