import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, pivot, given=None):
    given = list(nums) if given is None else given
    got = m.three_way(given, pivot)
    call = f"three_way({nums}, {pivot})"
    assert isinstance(got, (tuple, list)) and len(got) == 2, f"{call} returned {got!r}, expected a tuple (a, b)"
    a, b = got
    want = (sum(x < pivot for x in nums), sum(x <= pivot for x in nums))
    assert (a, b) == want, f"{call} returned {(a, b)}, expected {want}: {want[0]} smaller value(s), {want[1] - want[0]} equal"
    after = list(given)
    assert sorted(after) == sorted(nums), f"{call} must keep the same values; the list is now {after}"
    assert all(x < pivot for x in after[:a]), f"{call}: nums[:{a}] must be smaller than {pivot}; the list is now {after}"
    assert all(x == pivot for x in after[a:b]), f"{call}: nums[{a}:{b}] must equal {pivot}; the list is now {after}"
    assert all(x > pivot for x in after[b:]), f"{call}: nums[{b}:] must be larger than {pivot}; the list is now {after}"


class SwapsOnly(list):
    """A list that can be read, and changed one position at a time, and nothing else."""

    def _refuse(self, *args, **kwargs):
        raise AssertionError("change the list only by swapping two positions: nums[i], nums[j] = nums[j], nums[i]")

    append = extend = insert = pop = remove = clear = sort = reverse = _refuse
    __iadd__ = __imul__ = __delitem__ = _refuse

    def __setitem__(self, index, value):
        if isinstance(index, slice):
            self._refuse()
        super().__setitem__(index, value)


def test_examples():
    check([5, 2, 8, 5, 1, 9, 5], 5)
    check([4, 7, 1], 5)
    check([6, 6], 6)
    check([], 3)


def test_pivot_not_in_the_list():
    check([4, 7, 1, 9, 2], 5)
    check([1, 2, 3], 10)
    check([1, 2, 3], 0)


def test_one_group_only():
    check([3, 3, 3, 3], 3)
    check([9, 8, 7], 2)
    check([1, 1, 0], 6)


def test_a_larger_value_comes_back_from_the_right_end():
    # after a swap with the right end, the value that arrives has not been looked at yet
    check([9, 5, 1], 5)
    check([8, 9, 7, 1], 5)
    check([7, 7, 2, 7, 2], 7)


def test_short_lists():
    check([4], 4)
    check([4], 1)
    check([4], 9)
    check([2, 1], 2)
    check([], 0)


def test_negative_values():
    check([-3, 0, -1, 0, 2, -3], 0)
    check([-5, -2, -9], -5)


@pytest.mark.not_for("cpp", "rust", reason="a compiled answer works on a copy, so its swaps cannot be watched")
def test_changes_the_list_only_by_swaps():
    nums = [5, 2, 8, 5, 1, 9, 5, 3, 7]
    check(nums, 5, given=SwapsOnly(nums))
    nums = [2, 0, 1, 2, 0, 1, 1]
    check(nums, 1, given=SwapsOnly(nums))


def test_random_inputs():
    rng = random.Random(11)
    for _ in range(400):
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 10))]
        check(nums, rng.randint(-1, 7))


def test_large_input_in_one_pass():
    rng = random.Random(12)
    n = 200_000
    nums = [rng.randint(0, 9) for _ in range(n)]
    given = list(nums)
    got = tuple(m.three_way(given, 4))
    want = (sum(x < 4 for x in nums), sum(x <= 4 for x in nums))
    assert got == want, f"{n} digits with the pivot 4: expected the boundaries {want}, got {got}"
    a, b = got
    assert max(given[:a]) < 4 and set(given[a:b]) == {4} and min(given[b:]) > 4, "the three groups of the large list are not right"
    assert sorted(given) == sorted(nums), "the large list must keep the same values"
