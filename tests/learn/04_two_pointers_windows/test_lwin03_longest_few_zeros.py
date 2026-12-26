import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, k):
    best = 0
    for start in range(len(nums)):
        zeros = 0
        for end in range(start, len(nums)):
            if nums[end] == 0:
                zeros += 1
            if zeros <= k:
                best = max(best, end - start + 1)
    return best


def check(nums, k):
    got = m.longest_few_zeros(list(nums), k)
    want = brute(nums, k)
    assert got == want, f"longest_few_zeros({nums}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 0, 3, 0, 0, 2, 5], 1)
    check([1, 0, 3, 0, 0, 2, 5], 2)
    check([0, 0, 4, 4, 0], 0)
    check([0, 0], 0)
    check([6, 7], 5)
    check([], 3)


def test_no_zero_allowed():
    check([3, 0, 2, 2, 2, 0, 1], 0)
    check([0, 0, 0], 0)  # the window is empty after every round
    check([7, 7, 7], 0)


def test_more_zeros_allowed_than_there_are():
    check([0, 1, 0], 2)
    check([0, 1, 0], 9)
    check([4, 5], 0)


def test_values_other_than_zero_are_all_treated_alike():
    check([-3, 0, 8, 8, 0, -1, 2], 1)
    check([5, 5, 0, 5, 0, 0, 5, 5, 5], 1)


def test_longest_stretch_at_the_start_and_at_the_end():
    check([1, 1, 1, 0, 0, 1], 1)
    check([1, 0, 0, 1, 1, 1], 1)
    check([0, 1, 1, 0, 1, 1, 1, 0, 0], 1)


def test_single_values():
    check([0], 0)
    check([0], 1)
    check([4], 0)
    # an empty list has no stretch at all
    assert m.longest_few_zeros([], 0) == 0, "longest_few_zeros([], 0) should return 0"


def test_random_against_every_stretch():
    rng = random.Random(17)
    for _ in range(500):
        nums = [rng.choice([0, 0, 1, 2]) for _ in range(rng.randint(1, 12))]
        check(nums, rng.randint(0, 4))


def test_large_input_in_one_pass():
    k = 30_000
    nums = [1, 0] * 100_000  # 1, 0, 1, 0, ...
    got = m.longest_few_zeros(nums, k)
    # the best stretch starts and ends with a 1: k zeros and k + 1 ones
    assert got == 2 * k + 1, f"200000 values 1, 0, 1, 0, ... with k = {k}: expected {2 * k + 1}, got {got!r}"
