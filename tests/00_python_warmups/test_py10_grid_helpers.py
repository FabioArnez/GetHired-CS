import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute_neighbours(r, c, rows, cols, diagonal):
    out = []
    for rr in range(rows):
        for cc in range(cols):
            dr, dc = abs(rr - r), abs(cc - c)
            if (rr, cc) != (r, c) and max(dr, dc) == 1 and (diagonal or dr + dc == 1):
                out.append((rr, cc))
    return sorted(out)


def random_grid(rng):
    rows, cols = rng.randint(1, 5), rng.randint(1, 5)
    return [[rng.randint(0, 9) for _ in range(cols)] for _ in range(rows)]


def test_make_grid():
    g = m.make_grid(2, 3, 0)
    assert g == [[0, 0, 0], [0, 0, 0]]
    g[0][0] = 7
    assert g == [[7, 0, 0], [0, 0, 0]], f"changing g[0][0] changed other rows: {g} (rows are aliased)"
    assert m.make_grid(1, 1, "#") == [["#"]]


def test_neighbour_examples():
    assert sorted(m.neighbours4(0, 0, 3, 3)) == [(0, 1), (1, 0)]
    assert len(m.neighbours8(1, 1, 3, 3)) == 8
    assert sorted(m.neighbours4(1, 1, 3, 3)) == [(0, 1), (1, 0), (1, 2), (2, 1)]
    assert m.neighbours4(0, 0, 1, 1) == [], "a 1x1 grid has no neighbours"


def test_neighbours_against_brute_force():
    for rows in range(1, 5):
        for cols in range(1, 5):
            for r in range(rows):
                for c in range(cols):
                    got = sorted(m.neighbours4(r, c, rows, cols))
                    want = brute_neighbours(r, c, rows, cols, diagonal=False)
                    assert got == want, f"neighbours4({r}, {c}, {rows}, {cols}) = {got}, expected {want}"
                    got = sorted(m.neighbours8(r, c, rows, cols))
                    want = brute_neighbours(r, c, rows, cols, diagonal=True)
                    assert got == want, f"neighbours8({r}, {c}, {rows}, {cols}) = {got}, expected {want}"


def test_transpose_examples():
    assert m.transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert m.transpose([[1], [2]]) == [[1, 2]]
    assert m.transpose([]) == []
    got = m.transpose([[1, 2], [3, 4]])
    assert all(type(row) is list for row in got), f"rows must be lists, not tuples: {got}"


def test_rotate_examples():
    assert m.rotate_clockwise([[1, 2, 3], [4, 5, 6]]) == [[4, 1], [5, 2], [6, 3]]
    assert m.rotate_clockwise([[1, 2], [3, 4]]) == [[3, 1], [4, 2]]
    got = m.rotate_clockwise([[1, 2], [3, 4]])
    assert all(type(row) is list for row in got), f"rows must be lists, not tuples: {got}"


def test_random_against_index_formulas():
    rng = random.Random(1)
    for _ in range(100):
        g = random_grid(rng)
        before = copy.deepcopy(g)
        rows, cols = len(g), len(g[0])
        t = m.transpose(g)
        assert t == [[g[r][c] for r in range(rows)] for c in range(cols)], f"transpose({g}) = {t}"
        rot = m.rotate_clockwise(g)
        want = [[g[rows - 1 - j][i] for j in range(rows)] for i in range(cols)]
        assert rot == want, f"rotate_clockwise({g}) = {rot}, expected {want}"
        assert g == before, "the input grid must not be modified"
        four = g
        for _ in range(4):
            four = m.rotate_clockwise(four)
        assert four == g, "four clockwise rotations must give back the original grid"
