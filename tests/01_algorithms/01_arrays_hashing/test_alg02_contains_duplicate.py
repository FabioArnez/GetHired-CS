import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums):
    return any(nums[i] == nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums)))


def test_examples():
    assert m.contains_duplicate([4, 1, 7, 1]) is True
    assert m.contains_duplicate([4, 1, 7]) is False
    assert m.contains_duplicate([]) is False


def test_small_cases():
    assert m.contains_duplicate([5]) is False
    assert m.contains_duplicate([5, 5]) is True
    assert m.contains_duplicate([-3, 0, 3]) is False
    assert m.contains_duplicate([-3, 0, -3]) is True
    assert m.contains_duplicate([9, 1, 2, 3, 4, 9]) is True, "duplicate at the two ends"


def test_does_not_modify_input():
    nums = [3, 1, 2, 1]
    m.contains_duplicate(nums)
    assert nums == [3, 1, 2, 1], f"input was modified to {nums} (sorted in place?)"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(0, 12))]
        got = m.contains_duplicate(list(nums))
        want = brute_force(nums)
        assert got == want, f"contains_duplicate({nums}) = {got}, expected {want}"


def test_large_input_is_fast():
    n = 30_000
    nums = list(range(n))
    random.Random(2).shuffle(nums)
    start = time.perf_counter()
    got = m.contains_duplicate(nums)
    elapsed = time.perf_counter() - start
    assert got is False
    assert m.contains_duplicate(nums + [nums[0]]) is True
    assert elapsed < 0.5, f"took {elapsed:.2f} s on {n} distinct values; an O(n) set solution takes ~2 ms"
