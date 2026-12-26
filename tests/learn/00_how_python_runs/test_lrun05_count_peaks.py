import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    count = 0
    for i in range(len(nums)):
        has_left = i - 1 >= 0
        has_right = i + 1 <= len(nums) - 1
        if has_left and has_right and nums[i - 1] < nums[i] and nums[i] > nums[i + 1]:
            count += 1
    return count


def check(nums):
    got = m.count_peaks(list(nums))
    want = brute(nums)
    assert got is not None, f"count_peaks({nums}) returned None, expected {want}: does the function reach a return?"
    assert got == want, f"count_peaks({nums}) returned {got!r}, expected {want}"


def test_examples():
    check([1, 5, 2, 6, 3])
    check([1, 2, 3])
    check([2, 4, 4, 1])


def test_first_position_is_never_a_peak():
    # the first value is larger than both the second and the LAST one
    check([5, 1, 2])
    check([9, 3, 3, 4])
    check([8, 2])


def test_last_position_is_never_a_peak():
    check([2, 1, 7])
    check([1, 2, 3, 4])


def test_short_lists():
    check([])
    check([7])
    check([3, 8])


def test_exactly_three_values():
    check([1, 9, 1])
    check([9, 1, 9])
    check([1, 9, 9])


def test_equal_neighbours_are_not_peaks():
    check([3, 3, 3])
    check([1, 6, 6, 1])


def test_peaks_next_to_the_ends():
    check([0, 4, 0, 0, 4, 0])
    check([1, 3, 2, 3, 2, 3, 1])


def test_random_against_brute_force():
    rng = random.Random(13)
    for _ in range(400):
        nums = [rng.randint(0, 5) for _ in range(rng.randint(0, 9))]
        check(nums)
