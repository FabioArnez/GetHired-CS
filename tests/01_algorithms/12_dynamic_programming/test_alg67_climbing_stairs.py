import itertools
from math import comb

from gymlib.loader import load_for

m = load_for(__file__)


def brute(n):
    """Enumerate every sequence of 1s and 2s (of every length) and count those summing to n."""
    return sum(
        1 for length in range(n + 1) for moves in itertools.product((1, 2), repeat=length) if sum(moves) == n
    )


def closed_form(n):
    """Choose where the k two-steps go among the n - k moves."""
    return sum(comb(n - k, k) for k in range(n // 2 + 1))


def test_examples():
    for n, want in [(1, 1), (2, 2), (3, 3), (5, 8)]:
        got = m.climb_stairs(n)
        assert got == want, f"climb_stairs({n}) = {got}, expected {want}"


def test_zero_steps():
    assert m.climb_stairs(0) == 1, "climb_stairs(0) should be 1: one way to climb nothing (no moves)"


def test_small_against_brute_force():
    for n in range(0, 13):
        got, want = m.climb_stairs(n), brute(n)
        assert got == want, f"climb_stairs({n}) = {got}, expected {want} (enumerated all move sequences)"


def test_against_closed_form():
    for n in range(0, 26):
        got, want = m.climb_stairs(n), closed_form(n)
        assert got == want, f"climb_stairs({n}) = {got}, expected {want}"


def test_n_90_needs_dp():
    # Plain recursion makes ~10^18 calls here; a DP answers instantly.
    got, want = m.climb_stairs(90), closed_form(90)
    assert got == want, f"climb_stairs(90) = {got}, expected {want}"
