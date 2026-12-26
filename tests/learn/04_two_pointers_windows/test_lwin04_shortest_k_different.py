import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums, k):
    best = 0
    for start in range(len(nums)):
        seen = set()
        for end in range(start, len(nums)):
            seen.add(nums[end])
            if len(seen) >= k:
                length = end - start + 1
                if best == 0 or length < best:
                    best = length
                break
    return best


def check(nums, k):
    got = m.shortest_k_different(list(nums), k)
    want = brute(nums, k)
    assert got == want, f"shortest_k_different({nums}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 1, 2, 1, 3, 3], 3)
    check([1, 1, 2, 1, 3, 3], 2)
    check([1, 2, 2, 2, 3], 3)
    check([5, 5, 5], 1)
    check([5, 5, 5], 2)
    check([], 1)


def test_no_stretch_has_enough_different_values():
    check([4, 4, 4, 4], 2)
    check([1, 2, 1, 2], 3)
    check([7], 2)


def test_k_equal_to_one():
    check([9, 9, 3], 1)
    check([6], 1)


def test_the_whole_list_is_needed():
    check([1, 2, 2, 2, 2, 3], 3)
    check([8, 8, 8, 5], 2)
    check([1, 2, 3], 3)


def test_a_shorter_stretch_comes_later():
    check([1, 2, 2, 2, 3, 1, 2], 3)  # 3, 1, 2 at the end beats the first five values
    check([4, 4, 4, 7, 4, 4, 7, 9], 3)


def test_repeats_inside_the_best_stretch():
    check([1, 2, 1, 1, 3, 3, 2], 3)
    check([5, 6, 5, 6, 5, 7], 3)
    check([-1, 0, -1, 0, 2], 3)


def test_random_against_every_start():
    rng = random.Random(19)
    for _ in range(500):
        nums = [rng.randint(0, 4) for _ in range(rng.randint(0, 12))]
        check(nums, rng.randint(1, 5))


def test_large_input_in_one_pass():
    block, k = 100, 300
    nums = [p // block for p in range(100_000)]  # 100 zeros, 100 ones, 100 twos, ...
    got = m.shortest_k_different(nums, k)
    # the last value of one block, k - 2 whole blocks, the first value of the next block
    want = (k - 2) * block + 2
    assert got == want, f"blocks of {block} equal values with k = {k}: expected {want}, got {got!r}"

    nums = [1, 2] * 50_000
    got = m.shortest_k_different(nums, 3)
    assert got == 0, f"100000 values 1, 2, 1, 2, ... hold only two different values: expected 0 for k = 3, got {got!r}"
