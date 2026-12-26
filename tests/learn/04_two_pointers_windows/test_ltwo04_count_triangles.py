import bisect
import itertools
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(lengths):
    return sum(1 for x, y, z in itertools.combinations(sorted(lengths), 3) if x + y > z)


def with_bisect(lengths):
    """For every two shorter sticks, a binary search for the longest sticks they beat: O(n^2 log n)."""
    a = sorted(lengths)
    total = 0
    for j in range(1, len(a)):
        for i in range(j):
            total += bisect.bisect_left(a, a[i] + a[j], j + 1) - (j + 1)
    return total


def check(lengths):
    given = list(lengths)
    got = m.count_triangles(given)
    want = brute(lengths)
    assert got == want, f"count_triangles({lengths}) returned {got!r}, expected {want!r}"
    assert given == list(lengths), f"count_triangles({lengths}) changed its input to {given}"


def test_examples():
    check([4, 2, 3, 6])
    check([3, 3, 3, 3])
    check([1, 2, 3])
    check([10, 1, 1, 10])
    check([5, 9])


def test_fewer_than_three_sticks():
    assert m.count_triangles([]) == 0, "count_triangles([]) should be 0: there are no sticks"
    assert m.count_triangles([7]) == 0, "count_triangles([7]) should be 0: one stick is not a triangle"
    assert m.count_triangles([7, 7]) == 0, "count_triangles([7, 7]) should be 0: two sticks are not a triangle"


def test_flat_triangles_do_not_count():
    # the two shorter sticks together are exactly as long as the longest one
    check([1, 2, 3])
    check([5, 5, 10])
    check([2, 4, 6, 8])


def test_equal_lengths_are_counted_by_position():
    check([2, 2, 2])
    check([2, 2, 3, 3])
    check([1, 1, 1, 1, 1])
    check([6, 6, 1])


def test_input_in_any_order():
    check([9, 2, 7, 4, 5])
    check([8, 7, 6, 5, 4, 3])
    check([1, 100, 2, 99, 3, 98])


def test_one_long_stick():
    check([1, 1, 1, 50])
    check([3, 4, 5, 50])


def test_random_against_every_triple():
    rng = random.Random(4)
    for _ in range(400):
        lengths = [rng.randint(1, 12) for _ in range(rng.randint(0, 9))]
        check(lengths)


def test_large_input_of_equal_sticks():
    n = 2000
    got = m.count_triangles([7] * n)  # every triple is a triangle: about 1.3 * 10^9 of them
    want = n * (n - 1) * (n - 2) // 6
    assert got == want, f"{n} sticks of length 7: every triple is a triangle, expected {want}, got {got!r}"


def test_large_input_against_binary_search():
    rng = random.Random(8)
    lengths = [rng.randint(1, 10**6) for _ in range(700)]
    got = m.count_triangles(lengths)
    want = with_bisect(lengths)
    assert got == want, f"700 random lengths: expected {want} triangles, got {got!r}"
