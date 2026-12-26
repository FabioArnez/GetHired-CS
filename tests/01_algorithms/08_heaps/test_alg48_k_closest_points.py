import random
from collections import Counter

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def sq(p):
    return p[0] * p[0] + p[1] * p[1]


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "...]"


def check(points, k):
    """Any valid answer passes: k input points (as a sub-multiset) with the k smallest distances."""
    got = m.k_closest([list(p) for p in points], k)
    points_s, got_s = short(points), short(got)
    got_t = [tuple(p) for p in got]
    assert len(got_t) == k, f"k_closest({points_s}, {k}) returned {len(got_t)} points, expected {k}: {got_s}"
    extra = Counter(got_t) - Counter(tuple(p) for p in points)
    assert not extra, f"k_closest({points_s}, {k}) returned points not in the input (or too many copies): {dict(extra)}"
    want_d = sorted(sq(p) for p in points)[:k]
    got_d = sorted(sq(p) for p in got_t)
    assert got_d == want_d, (
        f"k_closest({points_s}, {k}) = {got_s}: squared distances {short(got_d)}, "
        f"expected the {k} smallest {short(want_d)}"
    )


def test_examples():
    got = m.k_closest([[1, 3], [-2, 2]], 1)
    assert [list(p) for p in got] == [[-2, 2]], f"k_closest([[1, 3], [-2, 2]], 1) = {got}, expected [[-2, 2]]"
    got = m.k_closest([[3, 3], [5, -1], [-2, 4]], 2)
    assert sorted(map(tuple, got)) == [(-2, 4), (3, 3)], f"expected [3, 3] and [-2, 4] in any order, got {got}"


def test_k_equals_n_returns_everything():
    check([[1, 1], [0, 0], [-3, 2]], 3)


def test_ties_at_the_boundary_accept_any_choice():
    check([[1, 0], [0, 1], [-1, 0], [0, -1], [2, 2]], 2)
    check([[3, 4], [-4, 3], [5, 0], [0, 0]], 3)


def test_duplicate_points_count_separately():
    check([[1, 1], [1, 1], [2, 2]], 2)
    check([[0, 0], [0, 0], [0, 0]], 2)


def test_random_against_sorting():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 30)
        points = [[rng.randint(-5, 5), rng.randint(-5, 5)] for _ in range(n)]  # many ties
        check(points, rng.randint(1, n))


def test_large_input():
    rng = random.Random(2)
    points = [[rng.randint(-(10**4), 10**4), rng.randint(-(10**4), 10**4)] for _ in range(10_000)]
    check(points, 5_000 if langs.compiled() else 100)  # k * n steps must be noticeable
