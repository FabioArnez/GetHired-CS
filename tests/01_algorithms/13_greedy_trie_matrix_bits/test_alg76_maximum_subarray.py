import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """Every (i, j) pair with a running sum: O(n^2)."""
    best = nums[0]
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            best = max(best, s)
    return best


def prefix_reference(nums):
    """Independent O(n) reference: max over j of P[j] - min(P[i] for i < j)."""
    best, prefix, min_prefix = nums[0], 0, 0
    for x in nums:
        prefix += x
        best = max(best, prefix - min_prefix)
        min_prefix = min(min_prefix, prefix)
    return best


def check(nums, want=None):
    original = list(nums)
    if want is None:
        want = brute(original)
    got = m.max_subarray(nums)
    assert got == want, f"max_subarray({original}) = {got}, expected {want}"
    assert nums == original, "max_subarray must not modify its input"


def test_examples():
    check([3, -4, 5, -1, 2, -6, 1], 6)
    check([5, -9, 6], 6)
    check([3, -1, 4], 6)
    check([-3, -1, -2], -1)


def test_single_element():
    check([7], 7)
    check([-7], -7)
    check([0], 0)


def test_all_negative_returns_the_largest_element():
    check([-5, -2, -8, -3], -2)
    check([-1, -1], -1)


def test_zeros_and_mixed():
    check([0, 0, 0])
    check([-1, 0, -2])
    check([2, -1, 2, -1, 2])


def test_random_against_brute_force():
    rng = random.Random(24)
    for _ in range(300):
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(1, 25))]
        check(nums)


def test_large_input_is_linear_time():
    rng = random.Random(25)
    nums = [rng.randint(-10_000, 10_000) for _ in range(100_000)]
    check(nums, prefix_reference(nums))
