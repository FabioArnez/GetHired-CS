import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(lengths, n):
    """Build every mix, its planks in the order of `lengths` so that each is built once: for small n only."""

    def mixes(first, left):
        if left == 0:
            return 1
        total = 0
        for k in range(first, len(lengths)):
            if lengths[k] <= left:
                total += mixes(k, left - lengths[k])
        return total

    return mixes(0, n)


def check(lengths, n):
    got = m.count_mixes(list(lengths), n)
    want = brute(lengths, n)
    assert got == want, f"count_mixes({lengths}, {n}) returned {got!r}, expected {want!r}"


EXAMPLES = [
    ([1, 3, 4], 5, 3),
    ([1, 3, 4], 7, 5),
    ([2, 5], 7, 1),
    ([2, 4], 7, 0),
    ([3], 0, 1),
]


def test_examples():
    for lengths, n, want in EXAMPLES:
        got = m.count_mixes(list(lengths), n)
        assert got == want, f"count_mixes({lengths}, {n}) returned {got!r}, expected {want!r}"


def test_the_order_of_the_planks_does_not_count():
    # 1 + 3 and 3 + 1 are one mix; counting laying orders would give 6 and 3
    check([1, 3, 4], 5)
    check([1, 2], 3)
    check([2, 1], 3)


def test_a_length_may_be_used_many_times():
    check([2], 8)
    check([3], 9)
    check([2, 3], 12)


def test_lengths_that_cannot_be_covered():
    check([2, 4], 7)
    check([5], 3)
    check([4, 6], 2)


def test_length_zero_has_one_mix():
    check([3], 0)
    check([1, 2, 5], 0)


def test_the_order_of_the_list_does_not_matter():
    a = m.count_mixes([4, 1, 3], 11)
    b = m.count_mixes([1, 3, 4], 11)
    want = brute([1, 3, 4], 11)
    assert a == want, f"count_mixes([4, 1, 3], 11) returned {a!r}, expected {want!r}"
    assert b == want, f"count_mixes([1, 3, 4], 11) returned {b!r}, expected {want!r}"


def test_random_against_building_every_mix():
    rng = random.Random(41)
    for _ in range(300):
        lengths = rng.sample(range(1, 9), rng.randint(1, 4))
        check(lengths, rng.randint(0, 18))


def test_long_path_needs_the_row():
    lengths = [1, 2, 5, 10, 20, 50, 100, 200]
    n = 3000
    table = [[1] + [0] * n]  # reference: one row for each plank length, each row built from the one above
    for p in lengths:
        above = table[-1]
        row = above[:]
        for c in range(p, n + 1):
            row[c] = above[c] + row[c - p]
        table.append(row)
    for length in range(n - 200, n + 1, 10) if langs.compiled() else [n]:  # many paths: one is over in no time
        got = m.count_mixes(lengths, length)
        want = table[-1][length]
        assert got == want, f"8 plank lengths, n = {length}: returned {got!r}, expected {want!r}"
