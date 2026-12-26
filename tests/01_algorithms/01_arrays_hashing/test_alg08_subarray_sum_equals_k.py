import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if sum(nums[i:j]) == k)


def check(nums, k):
    got = m.subarray_sum(list(nums), k)
    want = brute_force(nums, k)
    assert got == want, f"subarray_sum({nums}, {k}) = {got}, expected {want}"


def test_examples():
    assert m.subarray_sum([1, 2, 3, -2, 2], 3) == 4
    assert m.subarray_sum([2, -2, 2], 2) == 3
    assert m.subarray_sum([0, 0, 0], 0) == 6
    assert m.subarray_sum([1, 2], 7) == 0


def test_slices_starting_at_index_zero():
    assert m.subarray_sum([3], 3) == 1, "a slice starting at index 0 must count (did you seed the map with {0: 1}?)"
    assert m.subarray_sum([1, 2, 5], 3) == 1


def test_no_empty_slices():
    assert m.subarray_sum([1, 2, 3], 0) == 0, "empty slices do not count: nothing sums to 0 here"
    assert m.subarray_sum([5], 0) == 0


def test_negatives_break_sliding_window():
    check([1, -1, 1, -1], 0)
    check([-1, -1, 1], 0)
    check([3, 4, -7, 1, 3, 3, 1, -4], 7)
    check([-2, -3, -5], -5)


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(1, 14))]
        check(nums, rng.randint(-4, 4))


def test_large_input_is_linear():
    n, rounds = (20_000, 3) if langs.compiled() else (15_000, 1)
    start = time.perf_counter()
    for _ in range(rounds):
        got = m.subarray_sum([0] * n, 0)
    elapsed = time.perf_counter() - start
    assert got == n * (n + 1) // 2, f"every slice of {n} zeros sums to 0: expected {n * (n + 1) // 2}, got {got}"
    assert elapsed < 0.5, f"took {elapsed:.2f} s for n = {n}; the prefix-sum solution takes ~3 ms"
