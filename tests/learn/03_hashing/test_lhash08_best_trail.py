import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(points, leads_to):
    """Build each trail backwards: from every clue that leads nowhere, look for the clue before it by scanning."""
    scores = []
    for last in points:
        if last in leads_to:
            continue
        trail = [last]
        while True:
            before = [c for c, d in leads_to.items() if d == trail[-1]]
            if not before:
                break
            trail.append(before[0])
        scores.append(sum(points[c] for c in trail))
    return max(scores)


def check(points, leads_to):
    given = dict(points), dict(leads_to)
    got = m.best_trail(*given)
    want = brute(points, leads_to)
    assert got == want, f"best_trail({points}, {leads_to}) returned {got!r}, expected {want!r}"
    assert given == (points, leads_to), f"best_trail changed its input {points}, {leads_to}"


def test_examples():
    check({"well": 2, "gate": 5, "oak": 4, "barn": 8}, {"well": "gate", "oak": "well"})
    check({"a": -3, "b": 5}, {"a": "b"})
    check({"a": -4, "b": -1}, {})


def test_a_clue_without_links_is_a_trail():
    check({"a": 1, "b": 2, "c": 9}, {"a": "b"})
    check({"a": 7}, {})


def test_a_trail_may_not_begin_in_the_middle():
    points = {"b": 6, "c": 1, "a": -5}
    leads_to = {"b": "c", "a": "b"}
    got = m.best_trail(points, leads_to)
    assert got == 2, f"the only trail is a, b, c with -5 + 6 + 1 = 2; best_trail returned {got!r}"


def test_a_trail_may_not_stop_early():
    check({"a": 5, "b": -9, "c": 1}, {"a": "b"})


def test_all_scores_negative():
    check({"a": -2, "b": -3, "c": -10}, {"a": "b"})
    check({"a": -1}, {})


def test_random_against_backward_walks():
    rng = random.Random(8)
    for _ in range(400):
        names = list("abcdefghij")[: rng.randint(1, 10)]
        points = {c: rng.randint(-9, 9) for c in names}
        rng.shuffle(names)
        links = [(a, b) for a, b in zip(names, names[1:]) if rng.random() < 0.6]
        rng.shuffle(links)
        check(points, dict(links))


def test_large_trail_is_walked_once():
    names = [f"c{k}" for k in range(100_000)]
    points = {c: 1 for c in names}
    leads_to = dict(zip(names, names[1:]))
    got = m.best_trail(points, leads_to)
    assert got == len(names), f"one trail of {len(names)} clues with 1 point each: expected {len(names)}, got {got!r}"
