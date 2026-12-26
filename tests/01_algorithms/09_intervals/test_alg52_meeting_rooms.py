import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute_rooms(intervals):
    """Reference: the largest number of meetings in progress at any start time (half-open)."""
    return max((sum(s <= t < e for s, e in intervals) for t, _ in intervals), default=0)


def check(intervals, want=None):
    if want is None:
        want = brute_rooms(intervals)
    got = m.min_meeting_rooms([list(iv) for iv in intervals])
    assert got == want, f"min_meeting_rooms({intervals}) = {got}, expected {want}"


def test_examples():
    check([[0, 30], [5, 10], [15, 20]], 2)
    check([[7, 10], [2, 4]], 1)
    check([[1, 5], [5, 8]], 1)
    check([], 0)


def test_back_to_back_meetings_share_a_room():
    check([[1, 5], [5, 8], [8, 9], [9, 20]], 1)
    check([[5, 8], [1, 5], [8, 10], [1, 5]], 2)


def test_identical_and_nested_meetings():
    check([[1, 4]] * 5, 5)
    check([[1, 100], [2, 3], [4, 5], [6, 7]], 2)
    check([[1, 10], [2, 9], [3, 8], [4, 7]], 4)


def test_reuse_the_room_that_ends_first():
    # The most recently opened room ([2, 10]) is still busy at 4, but [1, 3]'s room is free.
    check([[1, 3], [2, 10], [4, 6]], 2)
    check([[1, 3], [2, 10], [4, 6], [6, 9], [3, 4]], 2)


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        intervals = []
        for _ in range(rng.randint(1, 15)):
            s = rng.randint(0, 20)
            intervals.append([s, s + rng.randint(1, 8)])
        check(intervals)


def test_large_input_is_fast():
    rng = random.Random(2)
    # Compiled answers: more and longer meetings need thousands of rooms, so that trying every room is slow.
    n, longest = (40_000, 500_000) if langs.compiled() else (20_000, 5_000)
    intervals = []
    for _ in range(n):
        s = rng.randint(0, 10**6)
        intervals.append([s, s + rng.randint(1, longest)])
    # Reference by events: at equal times, ends (-1) sort before starts (+1).
    events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
    want = cur = 0
    for _, d in events:
        cur += d
        want = max(want, cur)
    start = time.perf_counter()
    got = m.min_meeting_rooms([list(iv) for iv in intervals])
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong answer on {n} meetings: got {got}, expected {want}"
    assert elapsed < 0.5, f"took {elapsed:.2f}s for {n} meetings; the heap version needs ~0.02s (O(n^2)?)"
