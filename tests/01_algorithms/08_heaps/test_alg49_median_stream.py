import bisect
import math
import random
import statistics
import time

from gymlib.loader import load_for

m = load_for(__file__)


def run(values):
    """Add values one by one; after each add compare find_median with a sorted-list reference."""
    mf = m.MedianFinder()
    seen = []
    for i, x in enumerate(values):
        mf.add_num(x)
        bisect.insort(seen, x)
        got, want = mf.find_median(), statistics.median(seen)
        assert math.isclose(got, want, rel_tol=0, abs_tol=1e-9), (
            f"after add_num of {values[: i + 1]}, find_median() = {got}, expected {want}"
        )


def test_examples():
    mf = m.MedianFinder()
    mf.add_num(1)
    mf.add_num(2)
    assert mf.find_median() == 1.5
    mf.add_num(3)
    assert mf.find_median() == 2.0


def test_single_value():
    mf = m.MedianFinder()
    mf.add_num(-4)
    got = mf.find_median()
    assert got == -4, f"median of [-4] is -4, got {got}"


def test_sorted_reversed_and_duplicates():
    run([1, 2, 3, 4, 5, 6, 7])
    run([7, 6, 5, 4, 3, 2, 1])
    run([5, 5, 5, 1, 1, 9, 9, 5])
    run([-3, -1, -2, 0, -5])


def test_even_count_is_the_mean_not_integer_division():
    mf = m.MedianFinder()
    for x in (1, 4):
        mf.add_num(x)
    got = mf.find_median()
    assert got == 2.5, f"median of [1, 4] is 2.5, got {got}"


def test_instances_do_not_share_state():
    a, b = m.MedianFinder(), m.MedianFinder()
    for x in (1, 2, 3):
        a.add_num(x)
    b.add_num(100)
    assert a.find_median() == 2, f"median of [1, 2, 3] is 2, got {a.find_median()} (state shared between instances?)"
    assert b.find_median() == 100, f"median of [100] is 100, got {b.find_median()} (state shared between instances?)"


def test_random_streams_against_reference():
    rng = random.Random(1)
    for _ in range(100):
        run([rng.randint(-20, 20) for _ in range(rng.randint(1, 40))])


def test_long_stream_is_fast():
    # 50_000 adds, each followed by a median query. Two heaps need ~0.05s in total;
    # re-sorting at every query is O(n log n) per call and far too slow.
    rng = random.Random(2)
    values = [rng.randint(-(2**31), 2**31 - 1) for _ in range(50_000)]
    want = statistics.median(values)
    mf = m.MedianFinder()
    start = time.perf_counter()
    for i, x in enumerate(values):
        mf.add_num(x)
        mf.find_median()
        if i % 1000 == 999:
            elapsed = time.perf_counter() - start
            assert elapsed < 1.5, (
                f"{i + 1} add_num + find_median calls took {elapsed:.2f}s already; aim for O(log n) per add, O(1) per query"
            )
    got = mf.find_median()
    assert math.isclose(got, want, rel_tol=0, abs_tol=1e-6), f"median of the long stream: got {got}, expected {want}"
