import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, top):
    got = list(nums)
    result = m.limit_each(got, top)
    want = [min(x, top) for x in nums]
    assert result is None, f"limit_each returns nothing, it changes its argument; it returned {result!r}"
    assert got == want, f"after limit_each(nums, {top}) with nums = {nums}, nums is {got}, expected {want}"


def test_examples():
    check([3, 9, 5, 12], 6)
    check([7, 8], 6)


def test_all_values_above():
    check([10, 20, 30], 1)


def test_negative_values():
    check([-5, 0, 5], -2)


def test_random():
    rng = random.Random(1)
    for _ in range(100):
        check([rng.randint(-20, 20) for _ in range(rng.randint(1, 10))] + [21], rng.randint(-20, 20))
