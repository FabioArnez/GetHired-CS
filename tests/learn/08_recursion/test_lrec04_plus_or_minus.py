import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, target):
    """Try every row of signs."""
    return sum(1 for signs in itertools.product((1, -1), repeat=len(nums)) if sum(s * x for s, x in zip(signs, nums)) == target)


def by_totals(nums, target):
    """A second reference for long lists: how many rows of signs give each total, number by number."""
    ways = {0: 1}
    for x in nums:
        new: dict[int, int] = {}
        for total, count in ways.items():
            new[total + x] = new.get(total + x, 0) + count
            new[total - x] = new.get(total - x, 0) + count
        ways = new
    return ways.get(target, 0)


def check(nums, target):
    want = brute(nums, target)
    got = m.count_sign_ways(list(nums), target)
    assert got == want, f"count_sign_ways({nums}, {target}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 2, 3], 0)
    check([1, 1, 1, 1], 2)
    check([5], 5)
    check([5], 3)
    check([0, 0], 0)
    check([], 0)


def test_one_number():
    check([5], 5)
    check([5], -5)
    check([5], 0)


def test_empty_list():
    check([], 0)
    check([], 3)


def test_zeros_get_a_sign_too():
    check([0], 0)
    check([0, 0, 0], 0)
    check([0, 7], 7)
    check([0, 7], 1)


def test_negative_target():
    check([1, 2, 3], -6)
    check([1, 2, 3], -4)
    check([4, 4], -8)


def test_a_total_that_overshoots_can_come_back():
    # +9 +1 overshoots 2, and -8 repairs it: no branch may be cut off for being "too large"
    check([9, 1, 8], 2)
    check([10, 3, 7], 0)


def test_target_out_of_reach():
    check([1, 2], 10)
    check([2, 4, 6], 1)


def test_does_not_modify_the_input():
    nums = [1, 2, 3]
    m.count_sign_ways(nums, 0)
    assert nums == [1, 2, 3], f"count_sign_ways changed the list to {nums}"


def test_random_against_every_row_of_signs():
    rng = random.Random(31)
    for _ in range(300):
        nums = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
        check(nums, rng.randint(-10, 10))


def test_sixteen_numbers():
    rng = random.Random(32)
    nums = [rng.randint(0, 9) for _ in range(16)]
    for target in (0, 7, -12):
        want = by_totals(nums, target)
        got = m.count_sign_ways(nums, target)
        assert got == want, f"count_sign_ways({nums}, {target}) returned {got!r}, expected {want!r}"
