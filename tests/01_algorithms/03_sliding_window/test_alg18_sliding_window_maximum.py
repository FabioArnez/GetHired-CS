import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums, k):
    return [max(nums[i : i + k]) for i in range(len(nums) - k + 1)]


def check(nums, k):
    got = m.max_sliding_window(list(nums), k)
    want = brute_force(nums, k)
    assert got == want, f"max_sliding_window({nums}, {k}) = {got}, expected {want}"


def test_examples():
    assert m.max_sliding_window([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
    assert m.max_sliding_window([9, 8, 7, 6], 2) == [9, 8, 7]
    assert m.max_sliding_window([4], 1) == [4]


def test_window_of_one_and_whole_list():
    check([5, -2, 7, 0], 1)  # k = 1: the list itself
    check([5, -2, 7, 0], 4)  # k = n: a single window
    check([-5, -1, -9], 3)


def test_duplicates_and_monotone_inputs():
    check([2, 2, 2, 2], 2)
    check([1, 3, 3, 1, 3, 1], 2)
    check([1, 2, 3, 4, 5, 6], 3)  # increasing
    check([6, 5, 4, 3, 2, 1], 3)  # decreasing: the front must expire every step


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 25)
        k = rng.randint(1, n)
        check([rng.randint(-10, 10) for _ in range(n)], k)


def test_large_input_is_linear_time():
    # Decreasing input: the maximum leaves the window at every step, so "max of every slice" and
    # "recompute the max when it leaves" are O(n k). Doubling sizes with k = n / 2: those exceed the
    # 1 s budget after a few doublings; the deque handles all of them in well under 0.1 s.
    start = time.perf_counter()
    for n in (12_500, 25_000, 50_000, 100_000):
        k = n // 2
        nums = list(range(n, 0, -1))
        got = m.max_sliding_window(nums, k)
        assert got == nums[: n - k + 1], f"wrong maxima on a decreasing list (n = {n}, k = {k}): expected nums[i]"
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0, f"too slow: {elapsed:.2f} s spent by n = {n}, k = {k}: expected O(n) with a monotonic deque"
