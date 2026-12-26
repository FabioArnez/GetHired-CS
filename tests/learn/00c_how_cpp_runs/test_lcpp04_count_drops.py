import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums):
    want = sum(a > b for a, b in zip(nums, nums[1:]))
    got = m.count_drops(list(nums))
    assert got == want, f"count_drops({nums}) returned {got!r}, expected {want}"


def test_examples():
    check([5, 3, 4, 1])
    check([1, 2, 2])


def test_the_empty_list():
    check([])


def test_one_value():
    check([7])


def test_always_falling():
    check([5, 4, 3, 2, 1])


def test_random():
    rng = random.Random(4)
    for _ in range(200):
        check([rng.randint(-5, 5) for _ in range(rng.randint(0, 8))])
