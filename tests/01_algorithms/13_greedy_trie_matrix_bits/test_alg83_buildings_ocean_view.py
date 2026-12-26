import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(heights):
    """For every building, compare with all buildings to its right: O(n^2)."""
    return [i for i, h in enumerate(heights) if all(h > g for g in heights[i + 1 :])]


def check(heights, want=None):
    original = list(heights)
    if want is None:
        want = brute(original)
    got = m.ocean_view(heights)
    shown = original if len(original) <= 30 else f"<list of {len(original)}>"
    assert got == want, f"ocean_view({shown}) = {got if len(got) <= 30 else '...'}, expected {want if len(want) <= 30 else '...'}"
    assert heights == original, "ocean_view must not modify its input"


def test_examples():
    check([5, 1, 4, 2, 3], [0, 2, 4])
    check([4, 3, 2, 1], [0, 1, 2, 3])
    check([3, 1, 2, 6], [3])
    check([4, 2, 3, 1], [0, 2, 3])
    check([2, 2, 2], [2])


def test_edges():
    check([], [])
    check([5], [0])
    check([1, 2], [1])
    check([2, 1], [0, 1])


def test_ties_block_the_view():
    check([3, 1, 3], [2])
    check([5, 5, 1], [1, 2])


def test_random_against_brute_force():
    rng = random.Random(35)
    for _ in range(300):
        heights = [rng.randint(1, 8) for _ in range(rng.randint(0, 25))]
        check(heights)


def test_large_inputs_are_linear_time():
    n = 100_000
    check(list(range(n, 0, -1)), list(range(n)))  # strictly decreasing: every building sees the ocean
    check(list(range(1, n + 1)), [n - 1])  # strictly increasing: only the last one
    check([7] * n, [n - 1])
