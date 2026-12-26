import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def check(nums, k):
    want = sorted(nums, reverse=True)[k - 1]
    got = m.find_kth_largest(list(nums), k)
    assert got == want, f"find_kth_largest({nums}, {k}) = {got}, expected {want}"


def test_examples():
    assert m.find_kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
    assert m.find_kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4
    assert m.find_kth_largest([7], 1) == 7


def test_k_equals_one_and_n():
    nums = [4, -1, 9, 0, 3]
    check(nums, 1)  # the maximum
    check(nums, len(nums))  # the minimum


def test_duplicates_count_separately():
    check([3, 3, 1], 2)  # 3, not 1
    check([2, 2, 2, 1], 3)
    check([5, 5, 5, 5], 4)


def test_negatives():
    check([-5, -1, -3, -2], 2)
    check([-(2**40), 2**40, 0], 2)


def test_random_against_sorting():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 40)
        nums = [rng.randint(-20, 20) for _ in range(n)]
        check(nums, rng.randint(1, n))


def test_large_input_is_fast():
    rng = random.Random(2)
    n, k = 30_000, 15_000
    nums = [rng.randint(-(10**9), 10**9) for _ in range(n)]
    want = sorted(nums, reverse=True)[k - 1]
    start = time.perf_counter()
    got = m.find_kth_largest(list(nums), k)
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong answer on n={n}, k={k}: got {got}, expected {want}"
    assert elapsed < 1.0, f"took {elapsed:.2f}s for n={n}, k={k}; an O(n log k) heap needs ~0.02s (O(n*k)?)"
