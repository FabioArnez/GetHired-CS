import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(n, streets, start):
    """Reference without a stack: sweep over all streets again and again until no new junction is found."""
    reached = {start}
    changed = True
    while changed:
        changed = False
        for u, v in streets:
            if u in reached and v not in reached:
                reached.add(v)
                changed = True
    return sorted(reached)


def check(n, streets, start):
    got = m.one_way_reach(n, list(streets), start)
    want = brute(n, streets, start)
    assert got == want, f"one_way_reach({n}, {streets}, {start}) returned {got!r}, expected {want!r}"


def test_examples():
    check(4, [(0, 1), (1, 2), (3, 0)], 0)
    check(4, [(0, 1), (1, 2), (3, 0)], 3)
    check(3, [(0, 1), (1, 2), (2, 0)], 1)
    check(3, [(0, 1), (1, 0)], 2)


def test_streets_are_one_way():
    # from 2 nothing can be reached: both streets lead towards it
    check(3, [(0, 1), (1, 2)], 2)
    check(3, [(0, 1), (1, 2)], 1)
    check(5, [(4, 3), (3, 2), (2, 1), (1, 0)], 2)


def test_a_ring_does_not_trap_the_walk():
    check(4, [(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    check(2, [(0, 1), (1, 0)], 0)
    check(3, [(0, 0), (0, 1)], 0)  # a street from a junction to itself


def test_two_ways_to_the_same_junction():
    check(4, [(0, 1), (0, 2), (1, 3), (2, 3)], 0)
    check(4, [(0, 1), (0, 1), (1, 3)], 0)  # the same street listed twice


def test_no_streets_and_a_lonely_start():
    check(1, [], 0)
    check(4, [(1, 2), (2, 3)], 0)
    check(4, [(1, 2), (2, 3)], 1)  # reaches the missing lines, so the stub fails this test too


def test_result_is_sorted():
    got = m.one_way_reach(5, [(0, 4), (4, 2), (2, 3), (3, 1)], 0)
    assert got == [0, 1, 2, 3, 4], f"expected the sorted list [0, 1, 2, 3, 4], got {got!r}"


def test_random_against_repeated_sweeps():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 8)
        streets = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 10))]
        check(n, streets, rng.randrange(n))


def test_large_ring_with_shortcuts():
    n = 50_000
    streets = [(i, (i + 1) % n) for i in range(n)] + [(i, (i * 7) % n) for i in range(n)]
    got = m.one_way_reach(n, streets, 123)
    assert got == list(range(n)), f"a ring of {n} junctions: all of them can be reached, got {len(got)} junctions"
    streets = [(i + 1, i) for i in range(n - 1)]  # every street leads towards junction 0
    got = m.one_way_reach(n, streets, 0)
    assert got == [0], f"every street leads towards 0, so from 0 only [0] can be reached; got {len(got)} junctions"
