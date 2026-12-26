import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums):
    want = next((x for x in reversed(nums) if x % 2 == 0), None)
    got = m.last_even(list(nums))
    assert got == want, f"last_even({nums}) returned {got!r}, expected {want!r}"


def test_examples():
    check([4, 7, 2, 9])


def test_zero_and_negative_numbers():
    check([3, 0, 5])
    check([-4, -3])


def test_random():
    rng = random.Random(3)
    for _ in range(100):
        check([rng.randint(-9, 9) for _ in range(rng.randint(0, 6))] + [2, 1])
