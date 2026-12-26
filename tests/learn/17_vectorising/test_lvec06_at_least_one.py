from fractions import Fraction

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def reference(p):
    # exact fractions: nothing is rounded before the very last step
    none = Fraction(1)
    for x in p:
        none *= 1 - Fraction(float(x))
    return float(1 - none)


def check(p):
    p = np.array(p, dtype=float)
    kept = p.copy()
    got = m.at_least_one(p)
    want = reference(kept)
    label = f"at_least_one({kept.tolist()})"
    assert np.ndim(got) == 0, f"{label} has shape {np.shape(got)}, expected a single number"
    assert np.isfinite(got), f"{label} returned {got}, expected {want}"
    assert abs(got - want) <= 1e-9 * want, f"{label} returned {got!r}, expected {want!r}"
    assert np.array_equal(p, kept), f"{label} changed its input"


def test_ordinary_probabilities():
    check([0.5, 0.5])
    check([0.1, 0.25, 0.7])


def test_tiny_probabilities_are_not_lost():
    check([1e-18, 3e-18])
    check([1e-300])


def test_small_probabilities_keep_their_digits():
    check([1e-9, 2e-9, 3e-9])
    check([1e-12] * 20)


def test_no_events_and_impossible_events():
    check([])
    check([0.0, 0.0])


def test_a_certain_event():
    check([0.2, 1.0])
    check([1.0, 1e-20, 1.0])


def test_random_probabilities_of_all_sizes():
    rng = np.random.default_rng(0)
    for _ in range(100):
        check(10.0 ** rng.uniform(-20, 0, size=rng.integers(1, 12)))


def test_a_million_rare_events():
    got = m.at_least_one(np.full(1_000_000, 1e-20))
    want = 1e-14  # the sum of all p; the exact answer differs from it only in the 15th digit
    assert abs(got - want) <= 1e-9 * want, f"a million events of probability 1e-20: returned {got!r}, expected about {want!r}"
