import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """Try every list of the same length that reads the same both ways, and keep the closest one."""
    values = sorted(set(nums)) or [0]
    best = len(nums)
    for cand in itertools.product(values, repeat=len(nums)):
        if cand == cand[::-1]:
            best = min(best, sum(a != b for a, b in zip(nums, cand)))
    return best


def check(nums):
    given = list(nums)
    got = m.changes_needed(given)
    want = brute(nums)
    assert got == want, f"changes_needed({nums}) returned {got!r}, expected {want!r}"
    assert given == list(nums), f"changes_needed({nums}) changed its input to {given}; it should only count"


def test_examples():
    check([7, 3, 9, 3, 7])
    check([1, 2, 3, 4])
    check([5, 8, 6, 2, 5])
    check([4, 9])


def test_already_a_mirror_image():
    check([2, 2])
    check([6, 1, 1, 6])
    check([3, 0, 3])


def test_every_pair_differs():
    check([1, 2])
    check([1, 2, 3, 4, 5, 6])
    check([9, 8, 7])


def test_the_middle_item_never_needs_a_change():
    check([1, 5, 2])
    check([4, 4, 7, 4, 4])
    check([1, 2, 9, 3, 1])


def test_short_lists():
    # the lists of length 0 and 1 never enter the loop, so they share a test with one that does
    check([])
    check([4])
    check([4, 4])
    check([4, 5])


def test_random_against_brute_force():
    rng = random.Random(11)
    for _ in range(300):
        nums = [rng.randint(0, 2) for _ in range(rng.randint(2, 7))]
        check(nums)


def test_long_list():
    n = 100_001
    nums = list(range(n))  # all different: every one of the n // 2 mirror pairs differs
    got = m.changes_needed(nums)
    assert got == n // 2, f"a list of {n} different values needs {n // 2} changes, got {got!r}"
    mirror = nums[: n // 2] + [-1] + nums[: n // 2][::-1]
    got = m.changes_needed(mirror)
    assert got == 0, f"a list of {n} values that reads the same both ways needs 0 changes, got {got!r}"
