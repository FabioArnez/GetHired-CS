import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(bookings, opens, closes):
    """Tick off every unit of time that a booking covers; the free times are the runs of units left over."""
    busy = set()
    for start, end in bookings:
        busy.update(range(start, end))
    free = []
    t = opens
    while t < closes:
        if t in busy:
            t += 1
            continue
        begin = t
        while t < closes and t not in busy:
            t += 1
        free.append([begin, t])
    return free


def check(bookings, opens, closes):
    got = m.free_times(copy.deepcopy(bookings), opens, closes)
    want = brute(bookings, opens, closes)
    assert got == want, f"free_times({bookings}, {opens}, {closes}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[10, 12], [9, 11], [15, 16]], 8, 18)
    check([[9, 17], [10, 11], [12, 13]], 8, 18)
    check([[8, 10], [10, 13]], 8, 13)
    check([[12, 14]], 8, 14)
    check([], 8, 18)


def test_no_bookings():
    check([], 0, 5)
    check([], 7, 8)


def test_free_time_before_the_first_and_after_the_last_booking():
    check([[3, 5]], 0, 9)
    check([[0, 5]], 0, 9)
    check([[3, 9]], 0, 9)
    check([[0, 9]], 0, 9)


def test_a_booking_inside_a_long_one_does_not_open_a_gap():
    # [12, 13] starts after [10, 11] has ended, but [9, 17] is still running
    check([[9, 17], [10, 11], [12, 13]], 8, 18)
    check([[4, 6], [1, 10], [2, 3], [7, 8]], 0, 12)


def test_touching_bookings_leave_no_free_time():
    check([[2, 4], [4, 7]], 0, 10)
    check([[4, 7], [0, 2], [2, 4]], 0, 7)


def test_unsorted_input():
    check([[15, 16], [9, 11], [10, 12]], 8, 18)
    check([[6, 7], [4, 5], [2, 3], [0, 1]], 0, 8)


def test_input_is_not_changed():
    bookings = [[15, 16], [9, 11], [10, 12]]
    before = copy.deepcopy(bookings)
    got = m.free_times(bookings, 8, 18)
    want = brute(before, 8, 18)
    assert got == want, f"free_times({before}, 8, 18) returned {got!r}, expected {want!r}"
    assert bookings == before, f"the list of bookings was changed: it was {before} and is now {bookings}"


def test_random_against_ticking():
    rng = random.Random(23)
    for _ in range(400):
        opens = rng.randint(0, 4)
        closes = opens + rng.randint(1, 22)
        bookings = []
        for _ in range(rng.randint(0, 7)):
            start = rng.randint(opens, closes - 1)
            bookings.append([start, rng.randint(start + 1, min(closes, start + 6))])
        check(bookings, opens, closes)


def test_large_times_need_a_sweep():
    # 50 000 bookings in a day of 10^12 units: the answer must come from the bookings, not from the clock
    n = 50_000
    step = 10**7
    bookings = [[k * step + 3, k * step + step] for k in range(n)]  # a gap of 3 units before every booking
    random.Random(9).shuffle(bookings)
    closes = 10**12
    want = [[k * step, k * step + 3] for k in range(n)] + [[n * step, closes]]
    got = m.free_times(bookings, 0, closes)
    assert got == want, (
        f"{n} bookings with a gap of 3 before each: expected {len(want)} free times, the first three "
        f"{want[:3]}, got {got[:3] if isinstance(got, list) else got!r} (and {len(got) if isinstance(got, list) else 0} in all)"
    )
