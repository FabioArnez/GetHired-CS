import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(n, roads, start, goal, closed):
    """Reference without a stack: sweep over all roads again and again until no new junction is found."""
    if start in closed or goal in closed:
        return False
    reached = {start}
    changed = True
    while changed:
        changed = False
        for u, v in roads:
            for a, b in ((u, v), (v, u)):
                if a in reached and b not in reached and b not in closed:
                    reached.add(b)
                    changed = True
    return goal in reached


def check(n, roads, start, goal, closed):
    roads_before = [list(road) for road in roads]
    closed_before = set(closed)
    got = m.can_travel(n, roads, start, goal, closed)
    want = brute(n, roads_before, start, goal, closed_before)
    call = f"can_travel({n}, {roads_before}, {start}, {goal}, {closed_before or 'set()'})"
    assert got is want, f"{call} returned {got!r}, expected {want!r}"
    assert closed == closed_before, f"{call} changed the set `closed` to {closed}"
    assert roads == roads_before, f"{call} changed the list `roads`"


def test_examples():
    check(4, [[0, 1], [1, 2], [2, 3]], 0, 3, set())
    check(4, [[0, 1], [1, 2], [2, 3]], 0, 3, {2})
    check(4, [[0, 1], [1, 3], [0, 2], [2, 3]], 0, 3, {1})
    check(3, [[0, 1]], 0, 2, set())


def test_roads_work_in_both_directions():
    check(4, [[0, 1], [1, 2], [2, 3]], 3, 0, set())
    check(3, [[1, 0], [2, 1]], 0, 2, set())
    check(4, [[3, 2], [1, 0], [2, 1]], 0, 3, set())


def test_start_or_goal_closed():
    check(3, [[0, 1]], 0, 1, {0})
    check(3, [[0, 1]], 0, 1, {1})
    check(2, [[0, 1]], 0, 0, {0})


def test_start_equals_goal():
    check(3, [[0, 1]], 1, 1, set())
    check(3, [], 2, 2, set())
    check(3, [], 2, 2, {0, 1})


def test_closures_that_cut_and_closures_that_do_not():
    square = [[0, 1], [1, 3], [0, 2], [2, 3]]
    check(4, square, 0, 3, {2})
    check(4, square, 0, 3, {1, 2})
    check(5, square + [[3, 4]], 0, 4, {3})
    check(5, square + [[3, 4]], 0, 4, {1})


def test_cycles_and_repeated_roads():
    check(3, [[0, 1], [1, 2], [2, 0]], 0, 2, {1})
    check(4, [[0, 1], [0, 1], [1, 0], [2, 3]], 0, 3, set())
    check(4, [[0, 1], [1, 2], [2, 0], [2, 3]], 1, 3, set())


def test_random_against_repeated_sweeps():
    rng = random.Random(11)
    for _ in range(400):
        n = rng.randint(1, 8)
        roads = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 9))]
        closed = {x for x in range(n) if rng.random() < 0.25}
        check(n, roads, rng.randrange(n), rng.randrange(n), closed)


def test_long_chain_needs_no_recursion():
    n = 100_000
    roads = [[i + 1, i] for i in range(n - 1)]  # listed "backwards": the route from 0 uses every road the other way
    assert m.can_travel(n, roads, 0, n - 1, set()) is True, f"a chain of {n} junctions: expected True from end to end"
    got = m.can_travel(n, roads, 0, n - 1, {n // 2})
    assert got is False, f"a chain of {n} junctions with junction {n // 2} closed: expected False, got {got!r}"
