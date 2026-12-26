import random

from gymlib.loader import load_for

m = load_for(__file__)


def same_diagonal(p, q):
    # q is reached from p by the same number of steps down and to the right (negative: up and to the left)
    return q[0] - p[0] == q[1] - p[1]


def brute(points):
    groups = []
    for p in points:
        for g in groups:
            if same_diagonal(g[0], p):
                g.append(p)
                break
        else:
            groups.append([p])
    return groups


def normalize(groups):
    return sorted(sorted(tuple(p) for p in g) for g in groups)


def check(points):
    got = m.group_by_diagonal(list(points))
    assert isinstance(got, list) and all(isinstance(g, list) for g in got), (
        f"group_by_diagonal({points}) returned {got!r}, expected a list of lists of points"
    )
    want = brute(points)
    assert normalize(got) == normalize(want), (
        f"group_by_diagonal({points}) returned {got!r}, expected the groups {want!r} (in any order)"
    )


def test_examples():
    check([(0, 0), (1, 3), (2, 2), (0, 2), (5, 5)])
    check([(2, 0), (0, 2)])
    check([(3, 1), (3, 1)])


def test_empty_and_single():
    check([])
    check([(4, 7)])


def test_the_other_direction_is_not_a_diagonal():
    # these all have the same row + col, but no two of them share a down-right diagonal
    check([(0, 3), (1, 2), (2, 1), (3, 0)])


def test_same_row_or_same_column_is_not_enough():
    check([(1, 0), (1, 1), (1, 2)])
    check([(0, 4), (1, 4), (2, 4)])


def test_duplicate_points_are_kept():
    check([(1, 1), (0, 0), (1, 1), (2, 3)])


def test_negative_coordinates():
    check([(-1, -1), (2, 2), (-3, 0), (0, 3), (0, -3)])


def test_long_diagonals():
    check([(k, k + 2) for k in range(6)] + [(k + 2, k) for k in range(6)])


def test_random_against_comparing_points():
    rng = random.Random(4)
    for _ in range(300):
        points = [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(rng.randint(0, 12))]
        check(points)


def test_large_input_in_one_pass():
    n = 40_000
    # 2 * n points on n different diagonals: comparing each point with every group would take far too long
    points = [(0, c) for c in range(n)] + [(7, c + 7) for c in range(n)]
    got = m.group_by_diagonal(points)
    assert isinstance(got, list), f"expected a list of groups, got {type(got).__name__}"
    assert len(got) == n, f"{2 * n} points on {n} diagonals: expected {n} groups, got {len(got)}"
    want = [[(0, c), (7, c + 7)] for c in range(n)]
    assert normalize(got) == want, "each group must hold the two points (0, c) and (7, c + 7) of one diagonal"
