import itertools
import random
import time
from collections import Counter

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums):
    """Every combination of three positions, O(n^3)."""
    return {tuple(sorted(t)) for t in itertools.combinations(nums, 3) if sum(t) == 0}


def reference_by_values(nums):
    """O(d^2) over the d distinct values, respecting multiplicities: fast enough for large tests."""
    cnt = Counter(nums)
    vals = sorted(cnt)
    out = set()
    for i, a in enumerate(vals):
        for b in vals[i:]:
            c = -a - b
            if c < b:
                break
            if c in cnt and all(cnt[v] >= k for v, k in Counter((a, b, c)).items()):
                out.add((a, b, c))
    return out


def check(nums, want=None):
    snapshot = list(nums)
    got = m.three_sum(nums)
    assert nums == snapshot, "three_sum must not modify its input (sort a copy)"
    assert isinstance(got, list), f"expected a list of triplets, got {type(got).__name__}"
    assert all(len(t) == 3 for t in got), f"every triplet needs 3 values: {got}"
    normalised = [tuple(sorted(t)) for t in got]
    assert len(normalised) == len(set(normalised)), f"three_sum({nums}) returned a triplet twice: {got}"
    want = brute_force(nums) if want is None else want
    assert set(normalised) == want, f"three_sum({nums}) = {sorted(normalised)}, expected {sorted(want)}"


def test_examples():
    check([-2, 0, 1, 1, 2, -1])
    assert sorted(tuple(sorted(t)) for t in m.three_sum([-2, 0, 1, 1, 2, -1])) == [(-2, 0, 2), (-2, 1, 1), (-1, 0, 1)]
    check([0, 0, 0, 0])
    check([1, 2, -4])


def test_small_and_empty():
    check([])
    check([0])
    check([0, 0])
    check([0, 0, 0])
    check([-1, 0, 1])


def test_duplicates_are_reported_once():
    check([-1, -1, -1, 2, 2, 2])
    check([-2, -2, 1, 1, 1, 1, 0, 0, 2, 2])
    check([3, -3, 0, 3, -3, 0, 0])


def test_values_need_enough_copies():
    check([-4, 2])  # fewer than 3 numbers
    check([-4, 2, 1])  # (-4, 2, 2) would need two 2s
    check([-4, 2, 2])  # now it works


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        check([rng.randint(-8, 8) for _ in range(rng.randint(0, 18))])


def test_large_input_is_quadratic():
    rng = random.Random(2)
    nums = [rng.randint(-2000, 2000) for _ in range(800)]
    want = reference_by_values(nums)
    start = time.perf_counter()
    got = m.three_sum(nums)
    elapsed = time.perf_counter() - start
    normalised = [tuple(sorted(t)) for t in got]
    assert len(normalised) == len(set(normalised)), "duplicate triplets in the output"
    assert set(normalised) == want, f"wrong triplets on the large input: {len(normalised)} found, {len(want)} expected"
    assert elapsed < 0.5, f"took {elapsed:.2f} s for n = 800; O(n^2) takes ~20 ms, O(n^3) takes seconds"
