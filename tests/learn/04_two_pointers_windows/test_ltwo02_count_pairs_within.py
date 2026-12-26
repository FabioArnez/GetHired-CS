import bisect
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, limit):
    return sum(1 for j in range(len(nums)) for i in range(j) if nums[i] + nums[j] <= limit)


def with_bisect(nums, limit):
    """For every position, a binary search for its last partner that fits: O(n log n), for the large inputs."""
    return sum(bisect.bisect_right(nums, limit - x, i + 1) - (i + 1) for i, x in enumerate(nums))


def check(nums, limit):
    given = list(nums)
    got = m.count_pairs_within(given, limit)
    want = brute(nums, limit)
    assert got == want, f"count_pairs_within({nums}, {limit}) returned {got!r}, expected {want!r}"
    assert given == list(nums), f"count_pairs_within({nums}, {limit}) changed its input to {given}"


def test_examples():
    check([1, 3, 4, 6, 9, 12], 10)
    check([2, 2, 2], 4)
    check([5, 6, 7], 10)
    check([-4, -1, 3], 0)
    check([8], 100)
    check([], 5)


def test_all_pairs_fit_or_none():
    check([1, 2, 3, 4, 5], 100)
    check([1, 2, 3, 4, 5], 9)
    check([1, 2, 3, 4, 5], 2)
    check([1, 2, 3, 4, 5], -1)


def test_sum_equal_to_the_limit_counts():
    check([3, 7], 10)
    check([3, 7], 9)
    check([1, 4, 5, 6, 9], 10)


def test_equal_values_are_counted_by_position():
    check([5, 5, 5, 5], 10)
    check([5, 5, 5, 5], 9)
    check([1, 1, 8, 8], 9)
    check([0, 0, 0], 0)


def test_negative_values_and_negative_limit():
    check([-9, -5, -5, -2, 0, 4], -6)
    check([-3, -2, -1], -4)
    check([-7, 7], 0)


def test_two_values():
    check([4, 6], 10)
    check([4, 6], 3)


def test_random_against_all_pairs():
    rng = random.Random(5)
    for _ in range(400):
        nums = sorted(rng.randint(-6, 12) for _ in range(rng.randint(0, 9)))
        check(nums, rng.randint(-10, 24))


def test_large_input_where_every_pair_fits():
    n = 200_000
    nums = [1] * n  # about 2 * 10^10 pairs: far too many to count one at a time
    got = m.count_pairs_within(nums, 2)
    want = n * (n - 1) // 2
    assert got == want, f"{n} ones with limit 2: every pair fits, expected {want}, got {got!r}"


def test_large_input_against_binary_search():
    rng = random.Random(9)
    n = 100_000
    nums = sorted(rng.randint(-10**6, 10**6) for _ in range(n))
    for limit in (-500_000, 0, 700_000):
        got = m.count_pairs_within(nums, limit)
        want = with_bisect(nums, limit)
        assert got == want, f"{n} sorted random values with limit {limit}: expected {want}, got {got!r}"
