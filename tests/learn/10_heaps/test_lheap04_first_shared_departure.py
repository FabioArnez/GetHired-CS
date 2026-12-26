import random
import time

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(timetables):
    """Count in how many timetables each minute occurs (a line never repeats a minute)."""
    count = {}
    for times in timetables:
        for minute in times:
            count[minute] = count.get(minute, 0) + 1
    shared = [minute for minute, lines in count.items() if lines >= 2]
    return min(shared) if shared else None


def check(timetables):
    copy = [list(times) for times in timetables]
    got = m.first_shared_departure(timetables)
    want = brute(copy)
    assert got == want, f"first_shared_departure({copy}) returned {got!r}, expected {want!r}"
    assert [list(times) for times in timetables] == copy, f"first_shared_departure changed its input {copy}"


def test_examples():
    check([[3, 10, 12], [5, 10, 20], [8, 12]])
    check([[1, 4], [2, 5], [3, 6]])
    check([[7], [7]])
    check([[2, 9], [], [9]])


def test_ranges_work_like_lists():
    check([range(4, 1000, 6), range(7, 1000, 9)])
    check([range(0, 50, 5), range(1, 50, 5)])


def test_shared_at_the_very_first_or_the_very_last_minute():
    check([[1, 5, 9], [1, 6, 8]])
    check([[1, 5, 9], [2, 6, 9]])
    check([[4], [1, 2, 3, 4]])


def test_three_lines_at_once_and_the_earlier_pair_wins():
    check([[2, 6], [3, 6], [4, 6]])
    check([[2, 6, 8], [3, 8], [4, 6]])


def test_no_shared_minute():
    check([[1, 3, 5], [2, 4, 6]])
    check([[10, 20, 30]])
    check([[], []])
    check([])


def test_lines_of_very_different_lengths():
    check([[50], list(range(0, 49)), [49, 50]])
    check([list(range(0, 40, 2)), [41], list(range(1, 42, 2))])


def test_negative_minutes():
    check([[-5, -1, 3], [-4, -1, 2]])
    check([[-5, 0], [-6, 1]])


def test_random_against_counting_everything():
    rng = random.Random(12)
    for _ in range(400):
        lines = rng.randint(1, 5)
        timetables = [sorted(rng.sample(range(25), rng.randint(0, 6))) for _ in range(lines)]
        check(timetables)


@pytest.mark.not_for("cpp", "rust", reason="a compiled answer receives a vector, and a range of 10^9 minutes does not fit into one")
def test_very_long_timetables_are_not_read_to_the_end():
    # Three lines that run for a billion minutes: 5, 19, 33, ... and 12, 22, 32, ... and 9, 31, 53, ...
    # The first and the third both leave at minute 75.
    timetables = [range(5, 10**9, 14), range(12, 10**9, 10), range(9, 10**9, 22)]
    assert brute([list(times[:50]) for times in timetables]) == 75
    start = time.perf_counter()
    got = m.first_shared_departure(timetables)
    elapsed = time.perf_counter() - start
    assert got == 75, f"lines leaving every 14 minutes from 5, every 10 from 12 and every 22 from 9: expected 75, got {got!r}"
    assert elapsed < 1.0, f"took {elapsed:.2f} s: stop at the first shared minute, do not read the timetables to the end"


def test_long_timetables_with_an_early_answer():
    # The same three lines, for a shorter time and as lists. An answer that reads or sorts everything first gives the
    # right minute here, but in C++ and Rust it needs thousands of times longer than a heap that stops at the answer.
    end = 10_000_000
    timetables = [list(range(5, end, 14)), list(range(12, end, 10)), list(range(9, end, 22))]
    start = time.perf_counter()
    got = [m.first_shared_departure(timetables) for _ in range(5)]
    elapsed = time.perf_counter() - start
    assert got == [75] * 5, f"lines leaving every 14 minutes from 5, every 10 from 12 and every 22 from 9: expected 75, got {got}"
    assert elapsed < 1.0, f"five calls took {elapsed:.2f} s: stop at the first shared minute, do not read the timetables to the end"


def test_many_lines_and_a_late_answer():
    k = 1000
    rounds = 2000 if langs.compiled() else 20
    # line i leaves at i, i + k, i + 2k, ...: no two of these lines ever share a minute. One extra line does.
    timetables = [range(i, rounds * k, k) for i in range(k)]
    answer = (rounds - 1) * k + 7
    timetables.append([answer])
    start = time.perf_counter()
    got = m.first_shared_departure(timetables)
    elapsed = time.perf_counter() - start
    assert got == answer, f"expected {answer} with {k + 1} lines, got {got!r}"
    assert elapsed < 1.0, (
        f"took {elapsed:.2f} s for {k + 1} lines and about {rounds * k} departures: finding the next departure "
        "should cost O(log k) with a heap, not a look at every line"
    )
