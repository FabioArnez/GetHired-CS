import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, target):
    best = None
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1, len(nums) + 1):
            total += nums[j - 1]
            if total == target and (best is None or j - i < best):
                best = j - i
    return best


def check(nums, target):
    got = m.shortest_stretch(list(nums), target)
    want = brute(nums, target)
    assert got == want, f"shortest_stretch({nums}, {target}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 1, 1, 2, 1], 3)
    check([3, 1, 2], 3)
    check([5, -2, 4], 7)
    check([4, 0, 6], 0)
    check([2, -2, 3], 0)
    check([1, 2], 0)
    check([1, 2, 3], 7)


def test_stretch_that_starts_at_the_beginning():
    check([3, 9], 3)
    check([2, 5, 1], 7)
    check([6], 6)


def test_the_whole_list():
    check([1, 2, 3, 4], 10)
    check([-1, -2, -3], -6)


def test_nearest_earlier_total_wins():
    # the total 0 occurs three times before the 5; only the latest gives the stretch [5]
    check([0, 0, 5], 5)
    check([1, -1, 1, -1, 4, 2], 6)
    check([2, 1, -1, 1, -1, 3], 3)


def test_target_zero_needs_at_least_one_value():
    check([1, 2], 0)
    check([7], 0)
    check([3, -3], 0)
    check([1, 0, 2], 0)


def test_negative_values_and_negative_target():
    check([4, -6, 1, 1], -5)
    check([-2, 5, -2, -2, 9], -4)
    check([10, -3, -3, -3, 10], 1)


def test_no_stretch_and_empty_input():
    check([2, 4, 6], 5)
    check([], 0)
    check([], 3)


def test_random_against_all_stretches():
    rng = random.Random(9)
    for _ in range(500):
        nums = [rng.randint(-4, 4) for _ in range(rng.randint(0, 10))]
        check(nums, rng.randint(-6, 6))


def test_large_input_in_one_pass():
    n = 100_000
    got = m.shortest_stretch([1] * n, n)
    assert got == n, f"{n} ones with target {n}: only the whole list works, expected {n}, got {got!r}"
    got = m.shortest_stretch([2] * n, 2 * n - 1)
    assert got is None, f"{n} twos can never add up to an odd target: expected None, got {got!r}"
    got = m.shortest_stretch([1, -1] * (n // 2) + [1, 1], 2)
    assert got == 2, f"only the two 1s at the end add up to 2 in a short stretch: expected 2, got {got!r}"
