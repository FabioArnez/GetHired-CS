import copy
import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute_intersection(first, second):
    """Reference: intersect every pair (O(m * n)) and sort."""
    out = []
    for a, b in first:
        for c, d in second:
            lo, hi = max(a, c), min(b, d)
            if lo <= hi:
                out.append([lo, hi])
    return sorted(out)


def check(first, second, want=None):
    if want is None:
        want = brute_intersection(first, second)
    got = m.interval_intersection(copy.deepcopy(first), copy.deepcopy(second))
    got = [list(iv) for iv in got]
    assert got == want, f"interval_intersection({first}, {second}) = {got}, expected {want}"


def random_disjoint(rng, k, lo=0, hi=60):
    """k sorted, disjoint closed intervals; some of them single points."""
    points = sorted(rng.sample(range(lo, hi), 2 * k))
    out = []
    for i in range(k):
        a, b = points[2 * i], points[2 * i + 1]
        out.append([a, a] if rng.random() < 0.15 else [a, b])
    return out


def test_examples():
    check(
        [[0, 2], [5, 10], [13, 23], [24, 25]],
        [[1, 5], [8, 12], [15, 24], [25, 26]],
        [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]],
    )
    check([[1, 3], [5, 9]], [], [])
    check([[1, 7]], [[3, 10]], [[3, 7]])


def test_empty_lists():
    check([], [], [])
    check([], [[1, 2]], [])


def test_touching_intervals_meet_in_one_point():
    check([[1, 3]], [[3, 5]], [[3, 3]])
    check([[3, 5]], [[1, 3]], [[3, 3]])
    check([[2, 2]], [[2, 2]], [[2, 2]])


def test_one_long_interval_spans_several():
    check([[0, 100]], [[1, 2], [5, 6], [50, 60], [99, 120]], [[1, 2], [5, 6], [50, 60], [99, 100]])
    check([[1, 2], [5, 6], [50, 60], [99, 120]], [[0, 100]], [[1, 2], [5, 6], [50, 60], [99, 100]])


def test_no_overlap_at_all():
    check([[1, 2], [7, 8]], [[3, 4], [9, 10]], [])


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(400):
        first = random_disjoint(rng, rng.randint(0, 8))
        second = random_disjoint(rng, rng.randint(0, 8))
        check(first, second)


def test_large_input_is_linear():
    # 5_000 short intervals in each list: comparing every pair is 2.5 * 10^7 steps.
    n = 10_000 if langs.compiled() else 5_000
    first = [[4 * i, 4 * i + 2] for i in range(n)]
    second = [[4 * i + 1, 4 * i + 3] for i in range(n)]
    want = [[4 * i + 1, 4 * i + 2] for i in range(n)]
    start = time.perf_counter()
    got = m.interval_intersection(first, second)
    elapsed = time.perf_counter() - start
    assert [list(iv) for iv in got] == want, "wrong answer on the large input"
    assert elapsed < 0.5, f"took {elapsed:.2f}s for 2 x {n} intervals; two pointers need ~0.005s (all pairs?)"
