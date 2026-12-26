import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def rotate(sorted_nums, k):
    return sorted_nums[k:] + sorted_nums[:k]


def check(nums, target):
    got = m.search_rotated(list(nums), target)
    want = nums.index(target) if target in nums else -1
    assert got == want, f"search_rotated({nums}, {target}) = {got}, expected {want}"


def test_examples():
    assert m.search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4
    assert m.search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
    assert m.search_rotated([6, 1, 3], 6) == 0
    assert m.search_rotated([1], 0) == -1
    assert m.search_rotated([], 5) == -1


def test_two_elements():
    # lo == mid here, the classic place for a strict-vs-non-strict comparison bug.
    for nums in ([3, 1], [1, 3]):
        for target in [0, 1, 2, 3, 4]:
            check(nums, target)


def test_every_rotation_every_target():
    rng = random.Random(1)
    for n in range(1, 12):
        base = sorted(rng.sample(range(0, 60, 2), n))  # even values: odd targets fall in the gaps
        for k in range(n):
            nums = rotate(base, k)
            for target in range(-1, 62):
                check(nums, target)


def test_large_input_is_logarithmic():
    n = 500_000
    base = list(range(0, 2 * n, 2))
    rng = random.Random(2)
    arrays = [rotate(base, k) for k in (0, 1, n // 3, n - 1)]
    start = time.perf_counter()
    for k in range(3_000):
        nums = arrays[k * len(arrays) // 3_000]  # one array after the other: a C++ or Rust answer gets each only once
        q = rng.randrange(-3, 2 * n + 3)
        got = m.search_rotated(nums, q)
        if 0 <= q < 2 * n and q % 2 == 0:
            ok = 0 <= got < n and nums[got] == q
        else:
            ok = got == -1
        assert ok, f"search_rotated(<rotated array of {n} even numbers>, {q}) = {got}: wrong answer"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(f"too slow: {k + 1} searches on n = {n} took over 1 s; expected O(log n) each")
