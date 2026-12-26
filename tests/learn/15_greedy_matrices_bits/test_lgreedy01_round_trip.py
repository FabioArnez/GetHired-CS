import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute(fuel, cost):
    """Try every start with a drive of its own, in order: the first one that gets round is the answer."""
    n = len(fuel)
    for start in range(n):
        tank = 0
        for k in range(n):
            i = (start + k) % n
            tank += fuel[i] - cost[i]
            if tank < 0:
                break
        else:
            return start
    return None


def check(fuel, cost):
    got = m.round_trip_start(list(fuel), list(cost))
    want = brute(fuel, cost)
    assert got == want, f"round_trip_start({fuel}, {cost}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 2, 6, 1], [3, 3, 2, 2])
    check([3, 1, 2], [2, 2, 2])
    check([2, 3, 1], [3, 3, 2])
    check([0, 5], [2, 3])
    check([4], [4])


def test_restart_skips_the_whole_failed_stretch():
    # the candidate 0 runs dry on leg 2; stations 1 and 2 are out as well
    check([3, 1, 0, 4, 2], [1, 2, 3, 1, 3])
    # two candidates die before the right one is found
    check([1, 0, 3, 0, 6], [2, 1, 1, 4, 2])


def test_not_enough_fuel_on_the_whole_ring():
    check([1, 1, 1], [2, 1, 1])
    check([5, 0, 0], [2, 2, 2])
    check([0], [1])


def test_last_candidate_must_cover_the_legs_before_it():
    # the last candidate survives to the end of the list, and the ring decides whether that is enough
    check([0, 0, 5], [1, 1, 3])  # total 0: station 2 gets round
    check([0, 0, 5], [1, 2, 3])  # total -1: nobody does
    check([2, 0, 0, 9], [3, 3, 3, 1])


def test_smallest_station_when_several_work():
    check([2, 2, 2], [2, 2, 2])
    check([1, 3, 1, 3], [2, 1, 2, 1])
    check([0, 0], [0, 0])


def test_random_against_trying_every_start():
    rng = random.Random(11)
    for _ in range(600):
        n = rng.randint(1, 8)
        fuel = [rng.randint(0, 6) for _ in range(n)]
        cost = [rng.randint(0, 6) for _ in range(n)]
        check(fuel, cost)


def test_random_with_a_balanced_ring():
    # fuel and cost add up to the same amount, so some station always works
    rng = random.Random(12)
    for _ in range(300):
        n = rng.randint(1, 8)
        fuel = [rng.randint(0, 6) for _ in range(n)]
        cost = fuel[:]
        rng.shuffle(cost)
        check(fuel, cost)


def test_large_ring_in_one_pass():
    n = 100_000
    # every station gives 1 litre and every leg burns 2, except the last station, which makes up for all of it
    fuel = [1] * (n - 1) + [n + 1]
    cost = [2] * n
    got = m.round_trip_start(fuel, cost)
    assert got == n - 1, f"on a ring of {n} stations where only the last one works, expected {n - 1}, got {got!r}"
    if langs.compiled():
        # Above, a drive from a wrong station ends at once. Here every drive goes on to the last leg before it fails, so
        # an answer that starts again at each station needs about n * n / 2 steps.
        n = 30_000
        got = m.round_trip_start([1] * n, [1] * (n - 1) + [2])
        assert got is None, f"{n} litres on offer on a ring that needs {n + 1}: expected None, got {got!r}"
