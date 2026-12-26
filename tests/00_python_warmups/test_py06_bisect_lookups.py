import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def test_grade_examples():
    assert m.grade(59.5) == "F"
    assert m.grade(60) == "D"
    assert m.grade(89.99) == "B"
    assert m.grade(100) == "A"


def test_grade_boundaries():
    cases = {0: "F", 59.999: "F", 60: "D", 69.5: "D", 70: "C", 79: "C", 80: "B", 90: "A", 95: "A"}
    for score, want in cases.items():
        got = m.grade(score)
        assert got == want, f"grade({score}) = {got!r}, expected {want!r} (intervals are [low, high))"


def test_examples():
    nums = [1, 2, 2, 2, 5, 7]
    assert m.count_in_range(nums, 2, 5) == 4
    assert m.count_in_range(nums, 3, 4) == 0
    assert m.floor_value([1, 3, 3, 8], 5) == 3
    assert m.floor_value([1, 3, 3, 8], 0) is None
    assert m.ceil_value([1, 3, 3, 8], 5) == 8
    assert m.ceil_value([1, 3, 3, 8], 9) is None


def test_edges():
    assert m.count_in_range([], 0, 10) == 0
    assert m.count_in_range([1, 2, 3], 3, 1) == 0, "lo > hi means an empty range"
    assert m.count_in_range([4, 4, 4], 4, 4) == 3, "both ends are inclusive"
    assert m.floor_value([], 1) is None and m.ceil_value([], 1) is None
    assert m.floor_value([1, 3, 3, 8], 3) == 3 and m.ceil_value([1, 3, 3, 8], 3) == 3, "x itself counts"
    assert m.floor_value([1, 3, 3, 8], 100) == 8
    assert m.ceil_value([1, 3, 3, 8], -100) == 1


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        nums = sorted(rng.randint(-10, 10) for _ in range(rng.randint(0, 15)))
        snapshot = list(nums)
        lo, hi, x = rng.randint(-12, 12), rng.randint(-12, 12), rng.randint(-12, 12)
        want = sum(1 for v in nums if lo <= v <= hi)
        got = m.count_in_range(nums, lo, hi)
        assert got == want, f"count_in_range({nums}, {lo}, {hi}) = {got}, expected {want}"
        want = max((v for v in nums if v <= x), default=None)
        got = m.floor_value(nums, x)
        assert got == want, f"floor_value({nums}, {x}) = {got}, expected {want}"
        want = min((v for v in nums if v >= x), default=None)
        got = m.ceil_value(nums, x)
        assert got == want, f"ceil_value({nums}, {x}) = {got}, expected {want}"
        assert nums == snapshot, "sorted_nums must not be modified"


def test_many_queries_are_logarithmic():
    n = 200_000
    nums = list(range(0, 2 * n, 2))  # even numbers 0 .. 2n-2
    rng = random.Random(2)
    queries = [(a, a + rng.randint(0, 1000)) for a in (rng.randint(0, 2 * n) for _ in range(300))]
    start = time.perf_counter()
    got = [m.count_in_range(nums, lo, hi) for lo, hi in queries]
    elapsed = time.perf_counter() - start
    want = [max(0, min(hi, 2 * n - 2) // 2 - (lo + 1) // 2 + 1) for lo, hi in queries]
    assert got == want, "wrong counts on the large input"
    assert elapsed < 0.3, (
        f"300 queries on {n} values took {elapsed:.2f} s; with bisect they take ~1 ms. Are you scanning the list?"
    )
