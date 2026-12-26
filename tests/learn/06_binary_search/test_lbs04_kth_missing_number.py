import math
import random
import time

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


class CountingList(list):
    """A list that counts how many of its values are read (by index, by slice, by a loop or by a scan)."""

    reads = 0

    def __getitem__(self, index):
        out = list.__getitem__(self, index)
        self.reads += len(out) if isinstance(index, slice) else 1
        return out

    def __iter__(self):
        for i in range(len(self)):
            self.reads += 1
            yield list.__getitem__(self, i)

    def __contains__(self, value):
        self.reads += len(self)
        return list.__contains__(self, value)


def brute(nums, k):
    present = set(nums)
    x = 0
    while k > 0:
        x += 1
        if x not in present:
            k -= 1
    return x


def one_pass(nums, k):
    # a second reference, for inputs on which counting upwards from 1 would take too long
    for i, v in enumerate(nums):
        if v - (i + 1) >= k:
            return k + i
    return k + len(nums)


def check(nums, k):
    got = m.kth_missing(list(nums), k)
    want = brute(nums, k)
    assert got == want, f"kth_missing({nums}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([2, 3, 4, 7, 11], 1)
    check([2, 3, 4, 7, 11], 5)
    check([2, 3, 4, 7, 11], 7)
    check([1, 2, 3, 4], 2)
    check([], 3)


def test_nothing_missing_inside_the_list():
    check([1], 1)
    check([1, 2, 3], 1)
    check([1, 2, 3, 4, 5, 6], 4)


def test_answer_in_front_of_the_list():
    check([5], 1)
    check([5], 4)
    check([10, 11, 12], 9)


def test_answer_just_around_a_value():
    # exactly k numbers are missing in front of a value: the answer is the number right below it
    check([5], 5)
    check([2, 3, 4, 7, 11], 3)
    check([2, 3, 4, 7, 11], 4)
    check([3, 6, 7], 2)
    check([3, 6, 7], 3)


def test_random_against_counting_upwards():
    rng = random.Random(31)
    for _ in range(500):
        nums = sorted(rng.sample(range(1, 40), rng.randint(0, 12)))
        k = rng.randint(1, 45)
        assert one_pass(nums, k) == brute(nums, k), "the test's second reference is wrong"
        check(nums, k)


def test_huge_k_and_huge_values():
    rng = random.Random(32)
    nums = sorted(rng.sample(range(1, 10**9), 2_000))
    for k in (1, 10**6, 123_456_789, 10**9):
        got = m.kth_missing(list(nums), k)
        want = one_pass(nums, k)
        assert got == want, f"with 2000 values up to 10^9 and k = {k}, kth_missing returned {got!r}, expected {want!r}"


@pytest.mark.not_for("cpp", "rust", reason="a compiled answer gets a copy of the list, so nobody can count what it reads")
def test_reads_few_values_of_a_long_list():
    rng = random.Random(33)
    n = 100_000
    values = sorted(rng.sample(range(1, 3 * n), n))
    limit = 2 * (math.ceil(math.log2(n)) + 2)
    for k in (1, 50, n, 2 * n - 7, 5 * n):
        nums = CountingList(values)
        got = m.kth_missing(nums, k)
        want = one_pass(values, k)
        assert got == want, f"on a sorted list of {n} values with k = {k}, kth_missing returned {got!r}, expected {want!r}"
        assert nums.reads <= limit, (
            f"kth_missing read {nums.reads} values of a sorted list of {n} for k = {k}; "
            f"a binary search reads about {math.ceil(math.log2(n))}, and the test allows {limit}"
        )


def test_many_searches_in_a_long_list():
    rng = random.Random(34)
    n, searches = (100_000, 5_000) if langs.compiled() else (100_000, 200)
    values = sorted(rng.sample(range(1, 3 * n), n))
    present = set(values)
    missing = [x for x in range(1, 5 * n) if x not in present]
    asked = [rng.randint(1, len(missing)) for _ in range(searches)]
    want = [missing[k - 1] for k in asked]
    start = time.perf_counter()
    got = [m.kth_missing(values, k) for k in asked]
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong answers for some of {searches} searches in a sorted list of {n} values"
    assert elapsed < 1, (
        f"{searches} searches in a sorted list of {n} values took {elapsed:.1f} s; "
        "each one should look at about 17 values, not walk along the list"
    )
