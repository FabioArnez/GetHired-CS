import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, target):
    got = m.two_sum_sorted(list(nums), target)
    assert isinstance(got, list) and len(got) == 2, f"expected a list [i, j], got {got!r}"
    i, j = got
    assert 0 <= i < j < len(nums), f"need 0 <= i < j < {len(nums)} (0-based), got {got}"
    assert nums[i] + nums[j] == target, (
        f"two_sum_sorted({nums}, {target}) = {got}, but nums[{i}] + nums[{j}] = {nums[i] + nums[j]}"
    )


def test_examples():
    assert m.two_sum_sorted([1, 2, 4, 8, 16], 12) == [2, 3]
    assert m.two_sum_sorted([-5, -2, 0, 3, 7], 1) == [1, 3]
    assert m.two_sum_sorted([2, 2, 3], 4) == [0, 1]


def test_ends_and_negatives():
    assert m.two_sum_sorted([1, 5], 6) == [0, 1]
    assert m.two_sum_sorted([-10, -3, 1, 4, 20], 10) == [0, 4]
    assert m.two_sum_sorted([-8, -4, -1, 0], -12) == [0, 1]
    check([0, 0, 1, 2], 0)


def test_does_not_use_one_element_twice():
    assert m.two_sum_sorted([1, 3, 5, 6], 6) == [0, 2], "3 + 3 is not allowed: there is only one 3"


def test_random():
    rng = random.Random(1)
    for _ in range(300):
        nums = sorted(rng.randint(-30, 30) for _ in range(rng.randint(2, 15)))
        i, j = sorted(rng.sample(range(len(nums)), 2))
        check(nums, nums[i] + nums[j])


def test_large_input_is_linear():
    n = 20_000
    nums = list(range(n))
    start = time.perf_counter()
    got = m.two_sum_sorted(nums, (n - 2) + (n - 1))
    elapsed = time.perf_counter() - start
    assert got == [n - 2, n - 1]
    assert m.two_sum_sorted(nums, 1) == [0, 1]
    assert elapsed < 0.5, f"took {elapsed:.2f} s for n = {n}; the two-pointer walk takes ~1 ms"
