import copy
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_merge(intervals):
    """Reference: keep merging any two overlapping intervals until none overlap, then sort."""
    ivs = [list(iv) for iv in intervals]
    changed = True
    while changed:
        changed = False
        for i in range(len(ivs)):
            for j in range(i + 1, len(ivs)):
                a, b = ivs[i], ivs[j]
                if a[0] <= b[1] and b[0] <= a[1]:  # closed intervals overlap
                    ivs[i] = [min(a[0], b[0]), max(a[1], b[1])]
                    del ivs[j]
                    changed = True
                    break
            if changed:
                break
    return sorted(ivs)


def check(intervals, want=None):
    if want is None:
        want = brute_merge(intervals)
    got = m.merge(copy.deepcopy(intervals))
    got = [list(iv) for iv in got]
    assert got == want, f"merge({intervals}) = {got}, expected {want}"


def test_examples():
    check([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]])
    check([[1, 4], [4, 5]], [[1, 5]])
    check([[4, 7], [1, 4]], [[1, 7]])
    check([], [])


def test_single_and_disjoint():
    check([[5, 5]], [[5, 5]])
    check([[1, 2], [3, 4]], [[1, 2], [3, 4]])  # closed intervals: a gap between 2 and 3
    check([[7, 8], [1, 2], [4, 5]], [[1, 2], [4, 5], [7, 8]])


def test_nested_intervals_keep_the_larger_end():
    check([[1, 10], [2, 3]], [[1, 10]])
    check([[1, 10], [2, 3], [4, 5], [9, 12]], [[1, 12]])


def test_points_duplicates_and_negatives():
    check([[2, 2], [2, 3]], [[2, 3]])
    check([[1, 3], [1, 3], [1, 3]], [[1, 3]])
    check([[-5, -1], [-2, 0], [3, 3], [0, 0]], [[-5, 0], [3, 3]])


def test_input_is_not_modified():
    intervals = [[8, 10], [1, 3], [2, 6], [15, 18]]
    before = copy.deepcopy(intervals)
    m.merge(intervals)
    assert intervals == before, (
        f"merge() modified its input: {before} became {intervals}. Sort a copy (sorted(...)) and append "
        f"new lists ([s, e]) instead of the caller's inner lists"
    )


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        intervals = []
        for _ in range(rng.randint(0, 12)):
            s = rng.randint(-10, 20)
            intervals.append([s, s + rng.randint(0, 5)])
        check(intervals)


def test_large_input_is_fast():
    rng = random.Random(2)
    intervals = []
    for _ in range(20_000):
        s = rng.randint(0, 10**7)
        intervals.append([s, s + rng.randint(0, 500)])
    want = [list(iv) for iv in sorted(intervals)]  # build the expected answer with a sweep
    merged = []
    for s, e in want:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    start = time.perf_counter()
    got = m.merge(copy.deepcopy(intervals))
    elapsed = time.perf_counter() - start
    assert [list(iv) for iv in got] == merged, "wrong answer on 20_000 random intervals"
    assert elapsed < 0.5, f"took {elapsed:.2f}s for 20_000 intervals; sort + one sweep needs ~0.02s (O(n^2)?)"
