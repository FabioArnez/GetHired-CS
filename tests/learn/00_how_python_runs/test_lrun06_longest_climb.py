import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    best = 0
    for start in range(len(nums)):
        for end in range(start, len(nums)):
            if all(nums[k] < nums[k + 1] for k in range(start, end)):
                best = max(best, end - start + 1)
    return best


def check(nums):
    got = m.longest_climb(list(nums))
    want = brute(nums)
    assert got is not None, f"longest_climb({nums}) returned None, expected {want}: does the function reach a return?"
    assert got == want, f"longest_climb({nums}) returned {got!r}, expected {want}"


def test_examples():
    check([3, 4, 9, 2, 5])
    check([5, 5, 5])
    check([9, 7, 1, 2, 3, 4])


def test_empty_and_single():
    check([])
    check([6])


def test_climb_that_ends_at_the_last_position():
    check([1, 2, 3])
    check([4, 1, 2])
    check([2, 1, 5, 6, 7])


def test_first_value_is_not_compared_with_the_last():
    # the first value is larger than the last one, which must not start a climb
    check([5, 1])
    check([3, 2, 1])
    check([7, 8, 2])


def test_equal_values_break_a_climb():
    check([1, 2, 2, 3])
    check([4, 4])


def test_falling_and_rising_lists():
    check([9, 6, 4, 1])
    check([1, 3, 5, 7, 9])


def test_negative_values():
    check([-5, -3, -1, -4, -2])
    check([-1, -1, -2])


def test_does_not_change_the_input():
    nums = [2, 3, 1, 4, 5, 6]
    got = m.longest_climb(nums)
    assert got == 4, f"longest_climb([2, 3, 1, 4, 5, 6]) returned {got!r}, expected 4"
    assert nums == [2, 3, 1, 4, 5, 6], f"longest_climb changed the caller's list: it is now {nums}"


def test_random_against_brute_force():
    rng = random.Random(17)
    for _ in range(400):
        nums = [rng.randint(0, 5) for _ in range(rng.randint(0, 9))]
        check(nums)


def test_a_thousand_values():
    nums = list(range(600)) + list(range(400))
    got = m.longest_climb(nums)
    assert got == 600, f"600 rising values followed by 400 rising values: expected 600, got {got!r}"
