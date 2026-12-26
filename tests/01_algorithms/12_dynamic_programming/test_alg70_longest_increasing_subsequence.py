import random
import time

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

EXAMPLES = [
    ([5, 1, 6, 2, 7, 3, 8], 4),
    ([4, 10, 4, 3, 8, 9], 3),
    ([7, 7, 7, 7], 1),
    ([], 0),
]


def brute(nums):
    """Try every subset of positions (bitmask) and keep the longest strictly increasing one."""
    n, best = len(nums), 0
    for mask in range(1 << n):
        picked = [nums[i] for i in range(n) if mask >> i & 1]
        if all(a < b for a, b in zip(picked, picked[1:])):
            best = max(best, len(picked))
    return best


def blocks(n_blocks, size):
    """Decreasing inside each block, increasing across blocks: the LIS has exactly n_blocks elements."""
    return [b * size + (size - 1 - j) for b in range(n_blocks) for j in range(size)]


@pytest.mark.parametrize("fn", ["lis_length_dp", "lis_length_fast"])
def test_examples(fn):
    f = getattr(m, fn)
    for nums, want in EXAMPLES:
        got = f(list(nums))
        assert got == want, f"{fn}({nums}) = {got}, expected {want}"


@pytest.mark.parametrize("fn", ["lis_length_dp", "lis_length_fast"])
def test_edge_cases(fn):
    f = getattr(m, fn)
    for nums, want in [([5], 1), ([1, 2], 2), ([2, 1], 1), ([-3, -2, -1], 3), ([3, 1, 2, 1, 2, 3], 3)]:
        got = f(list(nums))
        assert got == want, f"{fn}({nums}) = {got}, expected {want}"


@pytest.mark.parametrize("fn", ["lis_length_dp", "lis_length_fast"])
def test_random_against_brute_force(fn):
    f = getattr(m, fn)
    rng = random.Random(11)
    for _ in range(150):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(0, 10))]  # small range -> many ties
        got, want = f(list(nums)), brute(nums)
        assert got == want, f"{fn}({nums}) = {got}, expected {want}"


def test_dp_medium_size():
    nums = blocks(40, 50)  # n = 2000
    got = m.lis_length_dp(nums)
    assert got == 40, f"lis_length_dp(<2000 elements in 40 decreasing blocks>) = {got}, expected 40"


def test_fast_agrees_with_dp_on_medium_random():
    rng = random.Random(12)
    for _ in range(5):
        nums = [rng.randint(0, 300) for _ in range(300)]
        a, b = m.lis_length_fast(list(nums)), m.lis_length_dp(list(nums))
        assert a == b, f"lis_length_fast = {a} but lis_length_dp = {b} on the same random list of 300"


def test_fast_is_n_log_n():
    n_blocks, size = 200, 100  # n = 20000
    nums = blocks(n_blocks, size)
    start = time.perf_counter()
    got = m.lis_length_fast(nums)
    elapsed = time.perf_counter() - start
    assert got == n_blocks, f"lis_length_fast(<20000 elements in {n_blocks} blocks>) = {got}, expected {n_blocks}"
    assert elapsed < 1.0, (
        f"lis_length_fast took {elapsed:.1f} s on 20000 elements; the O(n log n) version takes ~0.01 s. "
        "Keep the sorted `tails` list and binary-search it."
    )
