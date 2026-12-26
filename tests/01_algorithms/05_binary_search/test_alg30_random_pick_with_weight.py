import random
import time
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


class ScriptedRng:
    """Returns the given values from .random(), one per call, and counts the calls."""

    def __init__(self, values):
        self.values = list(values)
        self.calls = 0

    def random(self):
        if self.calls >= len(self.values):
            raise AssertionError("rng.random() was called more times than expected (exactly once per pick)")
        v = self.values[self.calls]
        self.calls += 1
        return v


def check_scripted(weights, us_and_expected):
    us = [u for u, _ in us_and_expected]
    rng = ScriptedRng(us)
    picker = m.WeightedPicker(list(weights), rng=rng)
    for k, (u, want) in enumerate(us_and_expected):
        got = picker.pick()
        assert rng.calls == k + 1, f"pick() must call rng.random() exactly once (calls so far: {rng.calls})"
        assert got == want, (
            f"weights={weights}, u={u}: pick() = {got}, expected {want} "
            f"(index i owns [P[i-1], P[i]) on the line of length {sum(weights)}; u * W = {u * sum(weights)})"
        )


def test_example_boundaries():
    check_scripted([1, 3], [(0.0, 0), (0.25, 1), (0.9, 1), (0.2499, 0), (0.99999, 1)])


def test_zero_weights_are_never_picked():
    # P = [0, 1, 1, 4]: indices 0 and 2 own empty intervals.
    check_scripted([0, 1, 0, 3], [(0.0, 1), (0.125, 1), (0.25, 3), (0.5, 3), (0.99, 3)])
    check_scripted([0, 2], [(0.0, 1), (0.5, 1), (0.999, 1)])
    check_scripted([5, 0], [(0.0, 0), (0.999, 0)])


def test_single_weight():
    check_scripted([7], [(0.0, 0), (0.5, 0), (0.999, 0)])


def test_frequencies_match_weights():
    weights = [1, 3, 6]
    n = 30_000
    picker = m.WeightedPicker(weights, rng=random.Random(0))
    counts = Counter(picker.pick() for _ in range(n))
    assert set(counts) <= {0, 1, 2}, f"pick() returned indices outside range(3): {sorted(counts)}"
    for i, w in enumerate(weights):
        freq, want = counts[i] / n, w / sum(weights)
        # the standard deviation of freq is below 0.003 here; 0.015 is a very safe margin
        assert abs(freq - want) < 0.015, (
            f"weights={weights}: index {i} picked with frequency {freq:.3f}, expected {want:.3f}"
        )


def test_frequencies_random_weights():
    rng = random.Random(1)
    weights = [rng.randint(0, 9) for _ in range(20)] + [5]
    n = 50_000
    picker = m.WeightedPicker(weights, rng=random.Random(2))
    counts = Counter(picker.pick() for _ in range(n))
    for i, w in enumerate(weights):
        freq, want = counts[i] / n, w / sum(weights)
        if w == 0:
            assert counts[i] == 0, f"index {i} has weight 0 but was picked {counts[i]} times"
        assert abs(freq - want) < 0.012, f"index {i} (weight {w}): frequency {freq:.3f}, expected {want:.3f}"


def test_default_rng():
    picker = m.WeightedPicker([1, 1])
    seen = {picker.pick() for _ in range(200)}
    assert seen == {0, 1}, f"with weights [1, 1] and the default rng, 200 picks gave {sorted(seen)}"


def test_pick_is_logarithmic():
    n = 200_000
    weights = list(range(1, n + 1))
    picker = m.WeightedPicker(weights, rng=random.Random(3))
    start = time.perf_counter()
    for k in range(20_000):
        i = picker.pick()
        assert 0 <= i < n, f"pick() returned {i}, outside range({n})"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(
                f"too slow: only {k + 1} picks with {n} weights in 1 s; pick() must be O(log n) "
                "(precompute prefix sums in __init__, then binary search)"
            )
