import random
import time
from collections import deque

from gymlib.loader import load_for

m = load_for(__file__)


def brute(events):
    """The statement, word for word: search the whole waiting room on every call."""
    waiting = []  # (severity, arrival number, name)
    called = []
    for arrival, event in enumerate(events):
        if event is not None:
            waiting.append((event[0], arrival, event[1]))
        elif waiting:
            best = waiting[0]
            for patient in waiting:
                # more serious wins; on a tie the earlier arrival (already `best`) stays
                if patient[0] > best[0]:
                    best = patient
            waiting.remove(best)
            called.append(best[2])
    return called


def by_levels(events, levels):
    """A second reference that is fast enough for the large test: one queue per severity level."""
    rooms = {level: deque() for level in levels}
    order = sorted(levels, reverse=True)
    called = []
    for event in events:
        if event is not None:
            rooms[event[0]].append(event[1])
            continue
        for level in order:
            if rooms[level]:
                called.append(rooms[level].popleft())
                break
    return called


def check(events):
    got = m.call_order(list(events))
    want = brute(events)
    assert got == want, f"call_order({events}) returned {got!r}, expected {want!r}"


def test_examples():
    check([(2, "Ann"), (5, "Bob"), None, None])
    check([(3, "Zoe"), (3, "Al"), None, (7, "Cy"), None, None])
    check([None, (1, "Di"), None, None])


def test_most_serious_first():
    check([(1, "a"), (9, "b"), (5, "c"), None, None, None])
    check([(-3, "low"), (0, "mid"), (4, "high"), None, None, None])


def test_ties_go_by_arrival_not_by_name():
    # the names are in reverse alphabetical order, so comparing names would call them the wrong way round
    check([(4, "Zed"), (4, "Mia"), (4, "Abe"), None, None, None])
    check([(2, "y"), (2, "x"), None, (2, "a"), None, None])


def test_same_name_twice():
    check([(1, "Sam"), (1, "Sam"), (3, "Sam"), None, None, None])


def test_calls_with_nobody_waiting():
    check([None, None, (5, "a"), None, None, (2, "b"), None])
    check([None])
    check([])


def test_patients_left_waiting_are_not_returned():
    check([(4, "Ed"), (9, "Flo")])
    check([(4, "Ed"), (9, "Flo"), None])


def test_arrivals_between_calls():
    check([(5, "a"), (5, "b"), None, (5, "c"), (9, "d"), None, None, None])


def test_random_against_searching_the_waiting_room():
    rng = random.Random(10)
    names = ["zoe", "al", "mia", "bo", "cy", "al"]
    for _ in range(300):
        events = [
            None if rng.random() < 0.45 else (rng.randint(1, 3), rng.choice(names)) for _ in range(rng.randint(1, 14))
        ]
        check(events)
        assert by_levels(events, [1, 2, 3]) == brute(events)


def test_large_input_with_a_full_waiting_room():
    rng = random.Random(11)
    n = 20_000
    levels = [1, 2, 3, 4, 5]

    def patient(i):
        return (rng.choice(levels), f"p{n * 3 - i}")  # later arrivals get alphabetically smaller names

    events = [patient(i) for i in range(n)]  # the waiting room fills up
    for i in range(n, 2 * n):  # one call, one arrival: it stays full
        events.append(None)
        events.append(patient(i))
    events.extend([None] * n)  # and then it empties
    start = time.perf_counter()
    got = m.call_order(list(events))
    elapsed = time.perf_counter() - start
    want = by_levels(events, levels)
    assert got == want, (
        f"wrong order for {len(events)} events: the first patients called should be {want[:4]}, got "
        f"{got[:4] if isinstance(got, list) else got!r}"
    )
    assert elapsed < 1.0, (
        f"call_order took {elapsed:.2f} s for {len(events)} events, expected well under a second: "
        "is the waiting room searched or sorted on every call? A heap finds the next patient in O(log n)"
    )
