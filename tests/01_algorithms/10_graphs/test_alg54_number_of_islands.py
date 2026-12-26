import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def g(*rows):
    """g("110", "001") -> [["1", "1", "0"], ["0", "0", "1"]]"""
    return [list(r) for r in rows]


def brute_islands(grid):
    """Reference: union-find over land cells, joining right and down neighbours."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == "1":
                parent[(r, c)] = (r, c)
    for r, c in list(parent):
        for nb in ((r + 1, c), (r, c + 1)):
            if nb in parent:
                parent[find(nb)] = find((r, c))
    return len({find(x) for x in parent})


def check(grid, want=None):
    if want is None:
        want = brute_islands(grid)
    got = m.num_islands(copy.deepcopy(grid))
    shown = ["".join(r) for r in grid] if len(grid) <= 12 else f"<{len(grid)} rows>"
    assert got == want, f"num_islands({shown}) = {got}, expected {want}"


def test_examples():
    check(g("11000", "11000", "00100", "00011"), 3)
    check(g("10", "01"), 2)
    check([], 0)


def test_empty_rows_all_water_all_land():
    check([[]], 0)
    check(g("000", "000"), 0)
    check(g("111", "111"), 1)
    check(g("1"), 1)


def test_snake_shaped_island():
    check(g("11111", "00001", "11111", "10000", "11111"), 1)
    check(g("101", "010", "101"), 5)


def test_grid_is_not_modified():
    grid = g("11000", "11011", "00100")
    before = copy.deepcopy(grid)
    m.num_islands(grid)
    assert grid == before, "num_islands modified the caller's grid: keep your own visited set instead"


def test_random_against_union_find():
    rng = random.Random(1)
    for _ in range(300):
        rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        p = rng.random()
        grid = [["1" if rng.random() < p else "0" for _ in range(cols)] for _ in range(rows)]
        check(grid)


def test_large_all_land_grid_needs_no_deep_recursion():
    # One 300 x 300 island: a recursive flood fill goes tens of thousands of calls deep
    # and hits Python's recursion limit. Use an explicit stack or a deque.
    check([["1"] * 300 for _ in range(300)], 1)


def test_large_checkerboard():
    n = 300
    grid = [["1" if (r + c) % 2 == 0 else "0" for c in range(n)] for r in range(n)]
    check(grid, n * n // 2)
