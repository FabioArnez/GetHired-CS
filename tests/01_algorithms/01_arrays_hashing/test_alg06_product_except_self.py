import math
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums):
    return [math.prod(nums[:i] + nums[i + 1 :]) for i in range(len(nums))]


def check(nums):
    got = m.product_except_self(list(nums))
    want = brute_force(nums)
    assert got == want, f"product_except_self({nums}) = {got}, expected {want}"


def test_examples():
    assert m.product_except_self([2, 3, 4, 5]) == [60, 40, 30, 24]
    assert m.product_except_self([3, 0, 2, 4]) == [0, 24, 0, 0]
    assert m.product_except_self([-1, 2]) == [2, -1]


def test_zeros():
    check([0, 5])
    check([0, 0, 3])
    check([4, 0, -2, 0])
    check([1, 2, 3, 0])


def test_negatives_and_ones():
    check([-1, -1, -1])
    check([1, 1, 1, 1])
    check([-3, 2, -5, 7])


def test_does_not_modify_input():
    nums = [2, 3, 4]
    m.product_except_self(nums)
    assert nums == [2, 3, 4], f"input was modified to {nums}"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        check([rng.randint(-4, 4) for _ in range(rng.randint(2, 10))])


def test_large_input_is_linear():
    n = 20_000
    rng = random.Random(2)
    nums = [rng.choice([-1, 1]) for _ in range(n)]
    total = math.prod(nums)
    start = time.perf_counter()
    got = m.product_except_self(nums)
    elapsed = time.perf_counter() - start
    assert got == [total * x for x in nums], "wrong answer on the large input"  # x is +-1, so 1/x == x
    assert elapsed < 0.5, f"too slow: {elapsed:.2f} s for n = {n}; the two-pass O(n) solution takes ~5 ms"
