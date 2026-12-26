import bisect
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

    def index(self, *args):
        self.reads += len(self)
        return list.index(self, *args)

    def count(self, value):
        self.reads += len(self)
        return list.count(self, value)


def brute(nums, x):
    return min(nums, key=lambda v: (abs(v - x), v))


def check(nums, x):
    got = m.closest_value(list(nums), x)
    want = brute(nums, x)
    assert got == want, f"closest_value({nums}, {x}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 4, 9, 15], 10)
    check([1, 4, 9, 15], 4)
    check([1, 4, 9, 15], 12)
    check([1, 4, 9, 15], -7)
    check([1, 4, 9, 15], 99)
    check([5], 5)


def test_a_tie_goes_to_the_smaller_value():
    check([9, 15], 12)
    check([-4, 2, 8], -1)
    check([0, 2, 4, 6], 3)


def test_x_outside_the_list():
    check([3, 6, 8], 2)
    check([3, 6, 8], 9)
    check([7], -100)
    check([7], 100)


def test_repeated_values_and_negatives():
    check([2, 2, 2, 5, 5, 9], 4)
    check([2, 2, 2, 5, 5, 9], 3)
    check([-9, -9, -3, -3, 0], -5)
    check([-9, -9, -3, -3, 0], -6)
    check([4, 4, 4], 4)


def test_values_far_apart():
    # the distance between two of these values needs more than 32 bits
    check([-2_000_000_000, 2_000_000_000], 1_000_000_000)
    check([-2_000_000_000, 2_000_000_000], -1_000_000_000)
    check([-2_000_000_000, 2_000_000_000], 0)


def test_random_against_a_scan():
    rng = random.Random(5)
    for _ in range(500):
        nums = sorted(rng.randint(-20, 20) for _ in range(rng.randint(1, 10)))
        check(nums, rng.randint(-25, 25))


@pytest.mark.not_for("cpp", "rust", reason="a compiled answer gets a copy of the list, so nobody can count what it reads")
def test_reads_few_values_of_a_long_list():
    rng = random.Random(6)
    n = 200_000
    values = sorted(rng.randrange(-10**9, 10**9) for _ in range(n))
    limit = 3 * (math.ceil(math.log2(n)) + 2)
    for x in (values[0] - 5, values[-1] + 5, values[n // 3], values[n // 2] + 1, 0, values[-1], values[0]):
        nums = CountingList(values)
        got = m.closest_value(nums, x)
        want = brute(values, x)
        assert got == want, f"on a sorted list of {n} values, closest_value(nums, {x}) returned {got!r}, expected {want!r}"
        assert nums.reads <= limit, (
            f"closest_value read {nums.reads} values of a sorted list of {n} for x = {x}; "
            f"a binary search reads about {math.ceil(math.log2(n))}, and the test allows {limit}"
        )


def test_many_searches_in_a_long_list():
    rng = random.Random(7)
    n, searches = (500_000, 2_000) if langs.compiled() else (200_000, 200)
    values = sorted(rng.randrange(-10**9, 10**9) for _ in range(n))
    asked = [rng.randrange(-10**9, 10**9) for _ in range(searches)]
    want = []
    for x in asked:
        i = bisect.bisect_left(values, x)
        want.append(brute(values[max(i - 1, 0) : i + 1], x))
    start = time.perf_counter()
    got = [m.closest_value(values, x) for x in asked]
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong answers for some of {searches} searches in a sorted list of {n} values"
    assert elapsed < 1, (
        f"{searches} searches in a sorted list of {n} values took {elapsed:.1f} s; "
        "each one should look at about 20 values, not walk along the list"
    )
