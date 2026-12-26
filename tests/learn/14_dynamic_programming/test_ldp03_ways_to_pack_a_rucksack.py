import random
from itertools import combinations

from gymlib.loader import load_for

m = load_for(__file__)


def brute(weights, room):
    """Try every choice of items: 2^n of them, for short lists only."""
    count = 0
    for size in range(len(weights) + 1):
        for chosen in combinations(range(len(weights)), size):
            if sum(weights[i] for i in chosen) <= room:
                count += 1
    return count


def check(weights, room):
    got = m.count_packings(list(weights), room)
    want = brute(weights, room)
    assert got == want, f"count_packings({weights}, {room}) returned {got!r}, expected {want!r}"


EXAMPLES = [
    ([3, 4, 2], 6, 6),
    ([3, 4, 2], 9, 8),
    ([5, 5], 5, 3),
    ([7], 6, 1),
    ([], 4, 1),
]


def test_examples():
    for weights, room, want in EXAMPLES:
        got = m.count_packings(list(weights), room)
        assert got == want, f"count_packings({weights}, {room}) returned {got!r}, expected {want!r}"


def test_nothing_always_counts():
    check([], 0)
    check([4, 9], 0)
    check([4, 9], 3)


def test_an_item_is_packed_at_most_once():
    # walking the capacities upwards would pack the single item two or three times
    check([2], 6)
    check([1], 3)
    check([2, 3], 6)


def test_equal_weights_are_different_items():
    check([5, 5], 5)
    check([2, 2, 2], 4)
    check([1, 1, 1, 1], 2)


def test_items_that_are_too_heavy():
    check([7, 8], 6)
    check([7, 2, 9], 6)


def test_random_against_trying_every_choice():
    rng = random.Random(31)
    for _ in range(300):
        weights = [rng.randint(1, 7) for _ in range(rng.randint(0, 9))]
        check(weights, rng.randint(0, 16))


def test_many_items_need_the_row():
    # 60 items: 2^60 choices, but only 60 * 301 cell updates
    weights = [1 + (7 * i) % 13 for i in range(60)]
    room = 300
    ways = [[1] * (room + 1)]  # reference: the full table, one row for each item
    for w in weights:
        above = ways[-1]
        ways.append([above[c] + (above[c - w] if c >= w else 0) for c in range(room + 1)])
    got = m.count_packings(weights, room)
    assert got == ways[-1][room], f"60 items, room {room}: returned {got!r}, expected {ways[-1][room]!r}"
