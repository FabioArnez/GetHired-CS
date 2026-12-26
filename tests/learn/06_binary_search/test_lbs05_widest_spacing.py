import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(spots, k):
    """Try every choice of k spots and keep the one whose closest two stalls are furthest apart."""
    best = 0
    for chosen in itertools.combinations(spots, k):
        closest = min(b - a for a, b in zip(chosen, chosen[1:]))
        best = max(best, closest)
    return best


def check(spots, k):
    got = m.widest_spacing(list(spots), k)
    want = brute(spots, k)
    assert got == want, f"widest_spacing({spots}, {k}) returned {got!r}, expected {want!r}"


def test_examples():
    check([1, 2, 4, 8, 9], 3)
    check([1, 2, 4, 8, 9], 2)
    check([1, 2, 4, 8, 9], 5)
    check([10, 20], 2)


def test_two_stalls_take_the_two_ends():
    check([3, 4], 2)
    check([0, 5, 6, 7, 100], 2)
    check([-50, -10, 0, 30], 2)


def test_every_spot_is_used():
    check([1, 2, 3, 4], 4)
    check([1, 5, 6, 20], 4)
    check([2, 9, 16], 3)


def test_a_distance_equal_to_the_gap_is_enough():
    check([0, 5, 10, 15], 4)
    check([0, 5, 10, 15], 3)
    check([0, 4, 8, 9], 3)


def test_random_against_every_choice_of_spots():
    rng = random.Random(41)
    for _ in range(300):
        n = rng.randint(2, 9)
        spots = sorted(rng.sample(range(-30, 60), n))
        check(spots, rng.randint(2, n))


def test_long_street():
    # A street 10^9 long: trying the gaps one by one would take far too long, halving needs about 30 passes.
    rng = random.Random(42)
    n = 2_000
    spots = sorted(rng.sample(range(10**9), n))

    def can_place(gap, k):
        placed, last = 1, spots[0]
        for s in spots[1:]:
            if s - last >= gap:
                placed, last = placed + 1, s
        return placed >= k

    for k in (2, 3, 40, n):
        got = m.widest_spacing(list(spots), k)
        assert isinstance(got, int), f"widest_spacing returned {got!r}, expected an integer"
        assert can_place(got, k), f"with {n} spots and k = {k}, widest_spacing returned {got}, but {k} stalls do not fit with that gap"
        assert not can_place(got + 1, k), f"with {n} spots and k = {k}, widest_spacing returned {got}, but the gap {got + 1} works as well"
