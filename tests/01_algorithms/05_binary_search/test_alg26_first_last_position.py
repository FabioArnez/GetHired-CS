import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force(nums, target):
    idx = [i for i, v in enumerate(nums) if v == target]
    return [idx[0], idx[-1]] if idx else [-1, -1]


def check(nums, target):
    got = m.search_range(list(nums), target)
    want = brute_force(nums, target)
    assert got == want, f"search_range({nums}, {target}) = {got}, expected {want}"


def test_examples():
    assert m.search_range([5, 7, 7, 8, 8, 10], 8) == [3, 4]
    assert m.search_range([5, 7, 7, 8, 8, 10], 6) == [-1, -1]
    assert m.search_range([2, 2, 2], 2) == [0, 2]
    assert m.search_range([], 0) == [-1, -1]


def test_single_element():
    check([1], 1)
    check([1], 0)
    check([1], 2)


def test_ends_and_outside():
    nums = [1, 1, 2, 3, 3, 3, 9, 9]
    for target in [0, 1, 2, 3, 4, 9, 10]:
        check(nums, target)


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(0, 25)
        nums = sorted(rng.randint(-5, 5) for _ in range(n))
        for target in range(-6, 7):
            check(nums, target)


def test_all_equal_is_logarithmic():
    # "Find one match, then walk left and right" costs O(n) per call here.
    n = 500_000
    nums = [7] * n
    start = time.perf_counter()
    for k in range(2_000):
        got = m.search_range(nums, 7)
        assert got == [0, n - 1], f"search_range([7] * {n}, 7) = {got}, expected [0, {n - 1}]"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(
                f"too slow: {k + 1} calls on [7] * {n} took over 1 s; expected O(log n) per call "
                "(search for the boundaries instead of walking outwards)"
            )


def test_large_random_queries():
    rng = random.Random(2)
    nums = sorted(rng.randrange(1_000) for _ in range(100_000))
    first_seen, last_seen = {}, {}
    for i, v in enumerate(nums):
        first_seen.setdefault(v, i)
        last_seen[v] = i
    start = time.perf_counter()
    for k in range(2_000):
        q = rng.randrange(-5, 1_005)
        got = m.search_range(nums, q)
        want = [first_seen[q], last_seen[q]] if q in first_seen else [-1, -1]
        assert got == want, f"search_range(<100 000 sorted values>, {q}) = {got}, expected {want}"
        if time.perf_counter() - start > 1.0:
            raise AssertionError(f"too slow: {k + 1} queries took over 1 s; expected O(log n) per call")
