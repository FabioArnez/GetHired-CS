import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def cutoffs(events):
    """In C++ and Rust every event is a string, because a vector has one type of element: "50" for the score 50."""
    return m.cutoffs([str(event) for event in events] if langs.compiled() else events)


def brute(events):
    """Sort all the scores again after every event."""
    scores, places, notes = [], 0, []
    for event in events:
        if event == "+":
            places += 1
        elif event == "-":
            places -= 1
        else:
            scores.append(event)
        winners = sorted(scores, reverse=True)[:places]
        notes.append(winners[-1] if winners else None)
    return notes


def check(events):
    copy = list(events)
    got = cutoffs(events)
    want = brute(copy)
    assert got == want, f"cutoffs({copy}) returned {got!r}, expected {want!r}"
    assert events == copy, f"cutoffs changed its input {copy} to {events}"


def test_examples():
    check(["+", 50, 70, "+", 60])
    check([40, 90, "+", "+", "-"])
    check(["+", "+", 30, "-"])


def test_no_place_and_then_one():
    check([10, 30, 20, "+"])
    check([10, 30, 20])


def test_more_places_than_entries():
    check(["+", "+", "+", 5, 9, 7, 8])
    check(["+", "+", 5, "+", 3])


def test_a_beaten_score_comes_back():
    check(["+", 80, 90, 10, "+", "+"])
    check(["+", "+", 1, 2, 3, 4, "+"])


def test_places_taken_away_down_to_none():
    check(["+", "+", 60, 40, 50, "-", "-", "+"])
    check(["+", 60, "-", 70, "+", "-"])


def test_equal_and_negative_scores():
    check(["+", 5, 5, "+", 5, "-", 6])
    check(["+", -3, -8, 0, "+", -5])


def test_random_against_sorting_every_time():
    rng = random.Random(51)
    for _ in range(400):
        events, places = [rng.randint(-5, 9)], 0
        for _ in range(rng.randint(1, 16)):
            kind = rng.random()
            if kind < 0.25:
                events.append("+")
                places += 1
            elif kind < 0.4 and places > 0:
                events.append("-")
                places -= 1
            else:
                events.append(rng.randint(-5, 9))
        check(events)


def test_many_events():
    n = 60_000
    # one place, then rising scores: every score takes the place of the one before it
    events = ["+"] + list(range(n)) + ["+"] * n
    want = [None] + list(range(n)) + list(range(n - 2, -1, -1)) + [0]
    start = time.perf_counter()
    got = cutoffs(events)
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong notes for a place, {n} rising scores and {n} more places"
    assert elapsed < 1.5, f"took {elapsed:.2f} s for {len(events)} events: each one should cost O(log n)"
