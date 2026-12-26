import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    """The definition: 1 + the number of different values that are smaller."""
    return [len({y for y in nums if y < x}) + 1 for x in nums]


def check(nums):
    given = list(nums)
    got = m.ranks(given)
    want = brute(nums)
    assert got == want, f"ranks({nums}) returned {got!r}, expected {want!r}"
    assert given == nums, f"ranks({nums}) changed its input to {given}: build a sorted copy instead"


def test_examples():
    check([40, 10, 20, 30])
    check([50, 20, 50, 10])
    check([7, 7, 7])
    check([-5, 100, -5, 0])
    check([])


def test_answer_is_in_the_original_order():
    check([3, 1, 2])
    check([9, 8, 7, 6])
    check([1, 2, 3, 4])


def test_equal_values_share_a_rank_and_no_rank_is_left_out():
    # after the two 5s (rank 1) the next value has rank 2, not 3
    check([5, 5, 8])
    check([2, 9, 2, 9, 4])
    check([1, 1, 2, 2, 3, 3])


def test_negative_values_and_zero():
    check([0, -1, -10, 5])
    check([-3, -3, -3, -4])


def test_single_value():
    check([42])


def test_random_against_the_definition():
    rng = random.Random(14)
    for _ in range(400):
        nums = [rng.randint(-8, 8) for _ in range(rng.randint(0, 12))]
        check(nums)


def test_large_input_sorts_once():
    rng = random.Random(15)
    n = 50_000
    nums = [rng.randint(-(10**9), 10**9) for _ in range(n)]
    nums[::1000] = [7] * len(nums[::1000])  # some repeats
    given = list(nums)
    start = time.perf_counter()
    got = m.ranks(given)
    elapsed = time.perf_counter() - start
    rank = {value: r for r, value in enumerate(sorted(set(nums)), start=1)}
    want = [rank[x] for x in nums]
    assert got == want, (
        f"wrong ranks for {n} values: the first five should be {want[:5]}, got "
        f"{got[:5] if isinstance(got, list) else got!r}"
    )
    assert given == nums, "ranks() changed its input list: build a sorted copy instead"
    assert elapsed < 1.0, (
        f"ranks took {elapsed:.2f} s for {n} values, expected well under a second: sort once, outside any loop, "
        "and find each value's place with bisect or a dict, not with a scan such as list.index"
    )
