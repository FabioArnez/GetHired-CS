import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums):
    got = m.find_min(list(nums))
    assert got == min(nums), f"find_min({nums}) = {got}, expected {min(nums)}"


def test_examples():
    assert m.find_min([3, 4, 5, 1, 2]) == 1
    assert m.find_min([4, 5, 6, 7, 0, 1, 2]) == 0
    assert m.find_min([11, 13, 15, 17]) == 11
    assert m.find_min([2, 1]) == 1


def test_one_and_two_elements():
    check([5])
    check([1, 2])
    check([-3, -7])


def test_every_rotation():
    rng = random.Random(1)
    for n in range(1, 15):
        base = sorted(rng.sample(range(-100, 100), n))
        for k in range(n):
            check(base[k:] + base[:k])


def test_large_input_is_logarithmic():
    n = 500_000
    base = list(range(-n, n, 2))
    rotations = [0, 1, n // 4, n // 2 - 1]
    arrays = [base[k:] + base[:k] for k in rotations]
    start = time.perf_counter()
    for k in range(3_000):
        nums = arrays[k * len(arrays) // 3_000]  # one array after the other: a C++ or Rust answer gets each only once
        got = m.find_min(nums)
        assert got == -n, f"find_min(<rotated array of {len(nums)} values>) = {got}, expected {-n}"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(
                f"too slow: {k + 1} calls on n = {len(nums)} took over 1 s; expected O(log n) per call"
            )
