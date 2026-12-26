import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(nums):
    return sum(1 for j in range(len(nums)) for i in range(j) if nums[i] > nums[j])


def check(nums):
    given = list(nums)
    got = m.out_of_order(given)
    want = brute(nums)
    assert got == want, f"out_of_order({nums}) returned {got!r}, expected {want!r}"
    assert given == list(nums), f"out_of_order changed its input: {nums} became {given}"


def check_merge(left, right):
    got = m.merge_and_count(list(left), list(right))
    want = (sorted(left + right), sum(1 for x in left for y in right if x > y))
    assert isinstance(got, tuple) and len(got) == 2, f"merge_and_count({left}, {right}) returned {got!r}, expected a tuple (list, count)"
    assert got == want, f"merge_and_count({left}, {right}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 2, 3])
    check([3, 1, 2])
    check([2, 2, 1])
    check([4, 3, 2, 1])
    check_merge([2, 5], [1, 5, 7])


def test_equal_values_are_not_out_of_order():
    check([5, 5])
    check([3, 3, 3, 3])
    check([2, 1, 2, 1])
    check_merge([4, 4], [4, 4])


def test_merge_counts_pairs_across_the_two_lists():
    check_merge([1, 2, 3], [4, 5, 6])
    check_merge([4, 5, 6], [1, 2, 3])
    check_merge([1, 4, 6], [2, 3, 5])
    check_merge([7], [7])
    check_merge([3], [1, 2])


def test_short_lists():
    check([])
    check([9])
    check([1, 2])
    check([2, 1])


def test_negative_values_and_repeats():
    check([0, -1, -1, 3, -5])
    check([-2, -2, -3, 4, 4, 1])


def test_random_against_all_pairs():
    rng = random.Random(5)
    for _ in range(300):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]
        check(nums)


def test_random_merges():
    rng = random.Random(6)
    for _ in range(200):
        left = sorted(rng.randint(0, 8) for _ in range(rng.randint(1, 6)))
        right = sorted(rng.randint(0, 8) for _ in range(rng.randint(1, 6)))
        check_merge(left, right)


def check_two_large_halves():
    """For compiled answers: one large merge each time, because the time of many small ones is the time of the bridge."""
    n = 100_000
    low, high = list(range(n)), list(range(n, 2 * n))
    for left, right, want in [(high, low, n * n), (low, high, 0), (low, low, n * (n - 1) // 2)]:
        merged, count = m.merge_and_count(left, right)
        assert count == want, f"merging {n} values from {left[0]} on with {n} values from {right[0]} on: expected {want} pairs, got {count!r}"
        assert merged == sorted(left + right), f"merging {n} values from {left[0]} on with {n} values from {right[0]} on: the list is not right"


def test_large_input_in_n_log_n():
    if langs.compiled():
        return check_two_large_halves()
    n = 30_000
    got = m.out_of_order(list(range(n, 0, -1)))
    want = n * (n - 1) // 2
    assert got == want, f"{n} values in descending order: expected {want} pairs out of order, got {got!r}"
    got = m.out_of_order(list(range(n)))
    assert got == 0, f"{n} values in ascending order: expected 0 pairs out of order, got {got!r}"
    half = n // 2
    got = m.out_of_order(list(range(half, n)) + list(range(half)))
    want = half * (n - half)
    assert got == want, f"the upper half of 0..{n - 1} followed by the lower half: expected {want} pairs, got {got!r}"
