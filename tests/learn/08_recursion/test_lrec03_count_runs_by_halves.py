import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, lo, hi):
    return 1 + sum(1 for i in range(lo + 1, hi + 1) if nums[i] != nums[i - 1])


def check(nums, lo, hi):
    want = brute(nums, lo, hi)
    got = m.count_runs(list(nums), lo, hi)
    assert got == want, f"count_runs({nums}, {lo}, {hi}) returned {got!r}, expected {want!r}"


def test_examples():
    check([7, 7, 2, 2, 2, 7], 0, 5)
    check([7, 7, 2, 2, 2, 7], 1, 3)
    check([4, 4, 4, 4], 0, 3)
    check([1, 2, 3], 0, 2)
    check([5], 0, 0)


def test_one_and_two_values():
    check([5], 0, 0)
    check([5, 5], 0, 1)
    check([5, 6], 0, 1)


def test_a_run_that_crosses_the_cut_counts_once():
    # the cut of 0..3 lies between positions 1 and 2
    check([1, 2, 2, 3], 0, 3)
    check([4, 4, 4, 4], 0, 3)
    check([9, 9, 9, 9, 9, 9, 9], 0, 6)


def test_no_run_crosses_the_cut():
    check([1, 1, 2, 2], 0, 3)
    check([1, 2, 3, 4, 5], 0, 4)
    check([3, 1, 3, 1, 3, 1], 0, 5)


def test_every_range_of_a_small_list():
    nums = [2, 2, 5, 5, 5, 2, 7, 7, 2]
    for lo in range(len(nums)):
        for hi in range(lo, len(nums)):
            check(nums, lo, hi)


def test_does_not_modify_the_input():
    nums = [7, 7, 2, 2, 2, 7]
    m.count_runs(nums, 0, 5)
    assert nums == [7, 7, 2, 2, 2, 7], f"count_runs changed the list to {nums}"


def test_random_against_one_pass():
    rng = random.Random(21)
    for _ in range(300):
        nums = [rng.randint(0, 2) for _ in range(rng.randint(1, 14))]
        lo = rng.randint(0, len(nums) - 1)
        hi = rng.randint(lo, len(nums) - 1)
        check(nums, lo, hi)


def test_large_input_stays_shallow():
    rng = random.Random(22)
    n = 100_000
    nums = [rng.randint(0, 1) for _ in range(n)]
    want = brute(nums, 0, n - 1)
    got = m.count_runs(nums, 0, n - 1)
    assert got == want, f"on {n} random values of 0 and 1: returned {got!r}, expected {want!r}"
