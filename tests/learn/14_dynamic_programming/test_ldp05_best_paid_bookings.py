import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def fits(chosen, bookings):
    return all(bookings[a][1] <= bookings[b][0] for a, b in zip(chosen, chosen[1:]))


def best_total(bookings):
    """Brute force: try every selection of bookings."""
    n = len(bookings)
    best = 0
    for mask in range(1 << n):
        chosen = [i for i in range(n) if mask >> i & 1]
        if fits(chosen, bookings):
            best = max(best, sum(bookings[i][2] for i in chosen))
    return best


def check(bookings):
    got = m.best_bookings(list(bookings))
    want = best_total(bookings)
    assert isinstance(got, list), f"best_bookings({bookings}) returned {got!r}, expected a list of positions"
    assert all(isinstance(i, int) and 0 <= i < len(bookings) for i in got), (
        f"best_bookings({bookings}) returned {got!r}: every entry must be a position from 0 to {len(bookings) - 1}"
    )
    assert all(a < b for a, b in zip(got, got[1:])), (
        f"best_bookings({bookings}) returned {got!r}: the positions must be in increasing order, each one once"
    )
    assert fits(got, bookings), f"best_bookings({bookings}) returned {got!r}: two of these bookings overlap"
    total = sum(bookings[i][2] for i in got)
    assert total == want, f"best_bookings({bookings}) returned {got!r}, which earns {total}; {want} is possible"


def test_examples():
    check([(1, 4, 5), (2, 3, 2), (3, 6, 4), (4, 7, 6)])
    check([(0, 9, 7), (1, 2, 3), (2, 5, 3)])
    check([(1, 2, 1), (2, 3, 1), (3, 4, 1)])


def test_empty_and_single():
    assert m.best_bookings([(2, 3, 4)]) == [0], "one booking: expected [0]"
    assert m.best_bookings([]) == [], "no bookings: expected []"


def test_the_best_choice_need_not_end_with_the_last_booking():
    check([(1, 3, 9), (2, 4, 1)])
    check([(0, 2, 4), (2, 4, 4), (3, 5, 1)])


def test_touching_bookings_fit_and_overlapping_ones_do_not():
    check([(1, 5, 2), (5, 8, 2)])
    check([(1, 6, 2), (5, 8, 2)])
    check([(3, 4, 2), (3, 5, 3)])


def test_not_the_booking_just_before():
    # booking 2 cannot follow booking 1, but it can follow booking 0
    check([(0, 2, 5), (1, 4, 1), (3, 6, 5)])
    check([(0, 1, 2), (0, 5, 6), (1, 2, 2), (2, 3, 2), (5, 6, 1)])


def test_random_against_every_selection():
    rng = random.Random(14)
    for _ in range(250):
        bookings = []
        for _ in range(rng.randint(1, 9)):
            start = rng.randint(0, 9)
            bookings.append((start, start + rng.randint(1, 4), rng.randint(1, 9)))
        bookings.sort()
        check(bookings)


def test_many_bookings_in_a_row():
    n = 3000 if langs.compiled() else 400
    bookings = [(i, i + 1, 1 + i % 3) for i in range(n)]
    got = m.best_bookings(bookings)
    assert got == list(range(n)), f"{n} bookings that follow one another: expected all positions 0 to {n - 1}"
