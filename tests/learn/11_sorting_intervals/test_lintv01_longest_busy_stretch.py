import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(bookings):
    """Tick off every unit of time that is covered, then find the longest run of ticked units."""
    busy = set()
    for start, end in bookings:
        busy.update(range(start, end))
    best = 0
    for t in busy:
        if t - 1 not in busy:  # t is the first unit of a run
            length = 1
            while t + length in busy:
                length += 1
            best = max(best, length)
    return best


def check(bookings):
    got = m.longest_busy_stretch(copy.deepcopy(bookings))
    want = brute(bookings)
    assert got == want, f"longest_busy_stretch({bookings}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[8, 11], [1, 4], [3, 9], [5, 6], [13, 15]])
    check([[1, 4], [4, 6], [9, 10]])
    check([[1, 10], [2, 3], [4, 6]])
    check([[5, 7]])


def test_no_bookings_and_one_booking():
    check([])
    check([[3, 9]])


def test_a_booking_inside_a_long_one_does_not_end_the_group():
    # [20, 22] starts after [12, 13] has ended, but [10, 30] is still running
    check([[10, 30], [12, 13], [20, 22], [29, 35]])
    check([[2, 3], [1, 10], [4, 6], [8, 12]])


def test_touching_bookings_make_one_stretch():
    check([[1, 4], [4, 6]])
    check([[6, 9], [1, 3], [3, 6]])


def test_the_last_group_counts():
    # the longest stretch is the last one, which no gap ever closes
    check([[1, 2], [5, 6], [10, 19]])
    check([[1, 2], [4, 9], [8, 15]])


def test_the_longest_group_may_come_first_or_in_the_middle():
    check([[1, 9], [12, 13], [15, 16]])
    check([[1, 2], [4, 14], [16, 18]])


def test_input_is_not_changed():
    bookings = [[8, 11], [1, 4], [3, 9]]
    before = copy.deepcopy(bookings)
    got = m.longest_busy_stretch(bookings)
    want = brute(before)
    assert got == want, f"longest_busy_stretch({before}) returned {got!r}, expected {want!r}"
    assert bookings == before, f"the list of bookings was changed: it was {before} and is now {bookings}"


def test_random_against_ticking():
    rng = random.Random(11)
    for _ in range(400):
        bookings = []
        for _ in range(rng.randint(0, 8)):
            start = rng.randint(0, 20)
            bookings.append([start, start + rng.randint(1, 6)])
        check(bookings)


def test_large_times_need_a_sweep():
    # 60 000 bookings with times up to about 10^12: ticking off units of time is out of the question
    n = 60_000
    step = 10**7
    bookings = [[k * step, k * step + step + 5] for k in range(n)]  # each overlaps the next: one long stretch
    bookings.append([n * step + step + 100, n * step + step + 200])  # and a short one after a gap
    random.Random(5).shuffle(bookings)
    want = (n - 1) * step + step + 5
    got = m.longest_busy_stretch(bookings)
    assert got == want, f"expected {want} for {n} chained bookings, got {got!r}"
