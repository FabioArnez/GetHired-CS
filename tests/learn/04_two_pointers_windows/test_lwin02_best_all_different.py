import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, k):
    best = None
    for start in range(len(nums) - k + 1):
        window = nums[start : start + k]
        if len(set(window)) == k and (best is None or sum(window) > best):
            best = sum(window)
    return best


def check(nums, k):
    got = m.best_all_different(list(nums), k)
    want = brute(nums, k)
    assert got == want, f"best_all_different({nums}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 5, 4, 2, 9, 9, 9], 3)
    check([1, 2, 1, 2], 2)
    check([4, 4, 4], 2)
    check([-5, -1, -1, -7], 2)
    check([7], 1)
    check([8, 3], 3)


def test_no_stretch_counts():
    check([6, 6, 6, 6], 3)
    check([1, 2, 1, 2, 1], 3)  # three in a row always hold a repeat


def test_k_larger_than_the_list():
    check([5, 1], 3)
    check([], 1)
    check([2, 4, 6], 4)


def test_the_largest_sum_may_hold_a_repeat_and_then_does_not_count():
    check([9, 9, 1, 2], 2)  # 9 + 9 = 18 does not count; 9 + 1 = 10 does
    check([1, 2, 3, 8, 8, 8, 1], 3)


def test_a_value_that_left_may_come_back():
    # after the first 1 has left, [2, 3, 1] holds three different values again
    check([1, 1, 2, 3, 1], 3)
    check([5, 5, 5, 6, 7], 3)
    check([1, 2, 3, 1, 2, 3], 3)


def test_negative_sums():
    check([-4, -2, -9], 2)
    check([-3, -3, -8], 1)
    check([-1, -1], 2)


def test_k_equal_to_one_and_k_equal_to_the_length():
    check([3, 9, 9, 2], 1)
    check([3, 9, 2], 3)
    check([3, 9, 3], 3)


def test_random_against_checking_every_stretch():
    rng = random.Random(13)
    for _ in range(500):
        nums = [rng.randint(-3, 4) for _ in range(rng.randint(0, 10))]
        check(nums, rng.randint(1, 5))


def test_large_input_needs_the_update():
    n, k = 100_000, 40_000
    nums = list(range(n))  # all different: the last stretch has the largest sum
    got = m.best_all_different(nums, k)
    want = sum(range(n - k, n))
    assert got == want, f"the values 0 to {n - 1} with k = {k}: expected {want}, got {got!r}"

    nums[n - 1] = nums[n - 2]  # now every stretch that reaches the last value holds a repeat
    got = m.best_all_different(nums, k)
    want = sum(range(n - k - 1, n - 1))
    assert got == want, f"the same list with its last value repeated, k = {k}: expected {want}, got {got!r}"
