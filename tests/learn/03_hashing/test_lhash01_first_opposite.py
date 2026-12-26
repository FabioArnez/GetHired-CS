import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    for j in range(len(nums)):
        for i in range(j):
            if nums[i] == -nums[j]:
                return nums[j]
    return None


def check(nums):
    got = m.first_opposite(list(nums))
    want = brute(nums)
    assert got == want, f"first_opposite({nums}) returned {got!r}, expected {want!r}"


def test_examples():
    check([3, 5, -3, -5])
    check([1, 2, 3])


def test_zero_is_its_own_opposite():
    check([0, 4, 0])
    check([5, 0, 0])


def test_a_single_zero_is_not_a_pair():
    check([0, 4])
    check([7, 0, 3])


def test_returns_the_first_one():
    # both -2 and -9 have their opposite earlier; -2 comes first
    check([9, 2, 6, -2, -9])
    check([-1, 1, -1])


def test_random_against_nested_loops():
    rng = random.Random(3)
    for _ in range(300):
        nums = [rng.randint(-6, 6) for _ in range(rng.randint(1, 12))]
        check(nums)


def test_large_input_in_one_pass():
    n = 100_000
    nums = list(range(1, n)) + [-(n - 1)]
    got = m.first_opposite(nums)
    assert got == -(n - 1), f"expected {-(n - 1)} on a list of {n} values, got {got!r}"
