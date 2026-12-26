import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """Try every subset of houses (bitmask) with no two adjacent picked."""
    n, best = len(nums), 0
    for mask in range(1 << n):
        if mask & (mask >> 1):  # two adjacent bits set -> two adjacent houses
            continue
        best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


def check(nums, want=None):
    original = list(nums)
    got = m.rob(nums)
    if want is None:
        want = brute(original)
    assert got == want, f"rob({original}) = {got}, expected {want}"
    assert nums == original, "rob must not modify its input"


def test_examples():
    check([6, 1, 2, 7], 13)
    check([5, 3, 4, 11, 2], 16)
    check([2, 1, 1, 2], 4)
    check([], 0)


def test_one_and_two_houses():
    check([5], 5)
    check([0], 0)
    check([3, 10], 10)
    check([10, 3], 10)


def test_zeros():
    check([0, 0, 0, 0])
    check([0, 5, 0, 0, 5])


def test_random_against_brute_force():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(0, 14)
        check([rng.randint(0, 30) for _ in range(n)])


def test_long_street_bottom_up():
    n = 100_000
    rng = random.Random(8)
    # Big values on the even houses, small on the odd ones: the answer is the sum of the evens.
    nums = [rng.randint(100, 200) if i % 2 == 0 else rng.randint(0, 99) for i in range(n)]
    want = sum(nums[0::2])
    try:
        got = m.rob(nums)
    except RecursionError:
        pytest.fail(
            "RecursionError on 10^5 houses: a top-down recursion this deep exceeds Python's limit. "
            "Convert it to a bottom-up loop (see the DP guide: recursion -> memo -> table -> rolling)."
        )
    assert got == want, f"rob(<{n} houses>) = {got}, expected {want}"
