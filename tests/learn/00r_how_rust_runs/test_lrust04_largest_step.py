import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums):
    want = max((abs(a - b) for a, b in zip(nums, nums[1:])), default=None)
    got = m.largest_step(list(nums))
    assert got == want, f"largest_step({nums}) returned {got!r}, expected {want!r}"


def test_examples():
    check([4, 1, 9, 7])
    check([5, 5])


def test_too_short():
    check([5])
    check([])


def test_large_values():
    check([10**9, -(10**9)])


def test_random():
    rng = random.Random(4)
    for _ in range(200):
        check([rng.randint(-20, 20) for _ in range(rng.randint(0, 7))])
