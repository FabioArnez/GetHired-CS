import random

from gymlib.loader import load_for

m = load_for(__file__)


def test_examples():
    xs = [3, 1, 4, 1, 5]
    assert m.running_totals(xs) == [3, 4, 8, 9, 14]
    assert m.running_max(xs) == [3, 3, 4, 4, 5]
    assert m.diffs(xs) == [-2, 3, -3, 4]
    assert m.first_index_exceeding(xs, 8) == 3
    assert m.first_index_exceeding([1, 1], 5) == -1


def test_empty_and_single():
    assert m.running_totals([]) == []
    assert m.running_max([]) == []
    assert m.diffs([]) == []
    assert m.diffs([7]) == [], "one element has no neighbour: diffs([7]) must be []"
    assert m.running_totals([7]) == [7]
    assert m.first_index_exceeding([], 0) == -1


def test_negatives():
    xs = [-2, -5, 3, -1]
    assert m.running_totals(xs) == [-2, -7, -4, -5]
    assert m.running_max(xs) == [-2, -2, 3, 3], "running_max must start from xs[0], not from 0"
    assert m.first_index_exceeding(xs, -3) == 0
    assert m.first_index_exceeding([5, -10, 20], 6) == 2, "totals 5, -5, 15: the first > 6 is at index 2"


def test_threshold_is_strict():
    assert m.first_index_exceeding([2, 2, 2], 4) == 2, "totals 2, 4, 6: 4 is not > 4, so the answer is 2"


def test_returns_lists():
    for f in (m.running_totals, m.running_max, m.diffs):
        got = f([1, 2, 3])
        assert isinstance(got, list), f"{f.__name__} must return a list, got {type(got).__name__}"


def test_random_against_loops():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randint(0, 20)
        xs = [rng.randint(-10, 10) for _ in range(n)]
        totals, s = [], 0
        for x in xs:
            s += x
            totals.append(s)
        assert m.running_totals(xs) == totals, f"running_totals({xs})"
        assert m.running_max(xs) == [max(xs[: i + 1]) for i in range(n)], f"running_max({xs})"
        assert m.diffs(xs) == [xs[i + 1] - xs[i] for i in range(n - 1)], f"diffs({xs})"
        assert m.diffs(m.running_totals(xs)) == xs[1:], "diffs should undo running_totals"
        t = rng.randint(-15, 15)
        want = next((i for i, v in enumerate(totals) if v > t), -1)
        got = m.first_index_exceeding(xs, t)
        assert got == want, f"first_index_exceeding({xs}, {t}) = {got}, expected {want}"
