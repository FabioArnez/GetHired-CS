import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(weights, days):
    """Try every way to cut the queue into at most `days` consecutive groups; the heaviest group is the capacity."""
    n = len(weights)
    best = sum(weights)
    for groups in range(1, min(days, n) + 1):
        for cuts in itertools.combinations(range(1, n), groups - 1):
            edges = (0, *cuts, n)
            heaviest = max(sum(weights[a:b]) for a, b in zip(edges, edges[1:]))
            best = min(best, heaviest)
    return best


def days_needed(weights, capacity):
    """Days used by a truck of this capacity, or None if a single parcel is too heavy for it."""
    used, load = 1, 0
    for w in weights:
        if w > capacity:
            return None
        if load + w > capacity:
            used, load = used + 1, 0
        load += w
    return used


def check(weights, days):
    got = m.smallest_truck(list(weights), days)
    want = brute(weights, days)
    assert got == want, f"smallest_truck({weights}, {days}) returned {got!r}, expected {want!r}"


def test_examples():
    check([3, 5, 2, 6, 4], 3)
    check([3, 5, 2, 6, 4], 1)
    check([3, 5, 2, 6, 4], 5)
    check([3, 5, 2, 6, 4], 9)
    check([7], 1)


def test_one_day_carries_everything():
    check([1, 2, 3, 4], 1)
    check([9, 1, 1], 1)


def test_the_heaviest_parcel_must_fit():
    check([1, 1, 50, 1, 1], 5)
    check([1, 1, 50, 1, 1], 3)
    check([8, 8, 8], 3)
    check([2, 9], 7)


def test_the_order_of_the_parcels_matters():
    # sorted, these would fit into a smaller truck: [1, 1] and [5, 5] need 10, but the queue is 5, 1, 5, 1
    check([5, 1, 5, 1], 2)
    check([1, 9, 1, 9, 1], 3)
    check([4, 4, 1, 4, 4], 2)


def test_a_load_equal_to_the_capacity_is_allowed():
    check([4, 6, 5, 5], 2)
    check([3, 3, 3, 3], 2)


def test_random_against_every_way_to_cut():
    rng = random.Random(51)
    for _ in range(300):
        weights = [rng.randint(1, 12) for _ in range(rng.randint(1, 8))]
        check(weights, rng.randint(1, len(weights) + 1))


def test_heavy_parcels_and_many_of_them():
    # Sums around 10^13: trying the capacities one by one would never finish, halving needs about 45 passes.
    rng = random.Random(52)
    weights = [rng.randint(1, 10**9) for _ in range(20_000)]
    for days in (1, 7, 500, 20_000):
        got = m.smallest_truck(list(weights), days)
        assert isinstance(got, int), f"smallest_truck returned {got!r}, expected an integer"
        used = days_needed(weights, got)
        assert used is not None, (
            f"with 20000 parcels and {days} days, smallest_truck returned {got}, which cannot carry the heaviest parcel"
        )
        assert used <= days, (
            f"with 20000 parcels and {days} days, smallest_truck returned {got}, but that truck needs {used} days"
        )
        below = days_needed(weights, got - 1)
        assert below is None or below > days, (
            f"with 20000 parcels and {days} days, smallest_truck returned {got}, but a capacity of {got - 1} is enough as well"
        )
