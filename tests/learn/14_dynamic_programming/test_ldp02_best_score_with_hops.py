import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(cells):
    """Try every sequence of hops: exponential, for short rows only."""
    last = len(cells) - 1

    def from_cell(i):
        if i == last:
            return cells[i]
        best = None
        for hop in (2, 3):
            if i + hop <= last:
                rest = from_cell(i + hop)
                if rest is not None and (best is None or rest > best):
                    best = rest
        return None if best is None else cells[i] + best

    return from_cell(0)


def check(cells):
    got = m.best_hop_score(list(cells))
    want = brute(cells)
    assert got == want, f"best_hop_score({cells}) returned {got!r}, expected {want!r}"


EXAMPLES = [
    ([5, 9, 2, 4], 9),
    ([1, 8, -3, 2, 6], 4),
    ([2, 7, 5, -4, 1, 6, 3], 11),
    ([-1, -1, -5, -2, -3, -1], -4),
    ([7], 7),
    ([7, 3], None),
]


def test_examples():
    for cells, want in EXAMPLES:
        got = m.best_hop_score(list(cells))
        assert got == want, f"best_hop_score({cells}) returned {got!r}, expected {want!r}"


def test_shortest_rows():
    check([4])
    check([-4])
    check([4, 9])  # cell 1 cannot be reached: None
    check([4, 9, 1])  # one hop of 2
    check([4, 9, 1, 6])  # one hop of 3: cell 2 is no stepping stone, a hop of 1 does not exist


def test_cell_one_is_never_collected():
    # a huge number on cell 1 must not leak into any score
    check([1, 1000, 1, 1, 1])
    check([0, 1000, -5, -5, -5, -5])
    check([3, 99, 2, 2, 2, 2, 2])


def test_negative_numbers_and_a_trip_that_must_be_made():
    check([-1, -1, -5, -2, -3, -1])
    check([-3, 0, -3, -3, -3])
    check([-7, 5, -7])
    # with only negative numbers, 0 must not stand in for "no trip"
    check([-2, -9, -2, -2])


def test_random_against_trying_every_trip():
    rng = random.Random(22)
    for _ in range(400):
        cells = [rng.randint(-9, 9) for _ in range(rng.randint(1, 14))]
        check(cells)


def test_long_row_needs_a_loop():
    rng = random.Random(8)
    n = 100_000
    cells = [rng.randint(-50, 50) for _ in range(n)]
    best = [None] * n  # reference: the same table with None for "no trip"
    best[0] = cells[0]
    for i in range(2, n):
        options = [best[j] for j in (i - 2, i - 3) if j >= 0 and best[j] is not None]
        if options:
            best[i] = max(options) + cells[i]
    got = m.best_hop_score(cells)
    assert got == best[-1], f"on a row of {n} random cells: returned {got!r}, expected {best[-1]!r}"
