import math
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def reference_paths(grid):
    """Bottom-up DP, independent of recursion."""
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                continue
            if r == 0 and c == 0:
                dp[r][c] = 1
            else:
                dp[r][c] = (dp[r - 1][c] if r else 0) + (dp[r][c - 1] if c else 0)
    return dp[-1][-1]


def test_examples():
    assert m.count_paths_open(2, 2) == 2
    assert m.count_paths_open(3, 7) == 28
    assert m.count_paths([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == 2
    assert m.count_paths([[0, 1], [1, 0]]) == 0
    assert m.count_paths([[1]]) == 0


def test_single_row_column_and_cell():
    assert m.count_paths_open(1, 1) == 1
    assert m.count_paths_open(1, 9) == 1
    assert m.count_paths_open(9, 1) == 1
    assert m.count_paths([[0]]) == 1
    assert m.count_paths([[0, 0, 1, 0]]) == 0, "an obstacle in a single row blocks everything"


def test_blocked_start_or_end():
    assert m.count_paths([[1, 0], [0, 0]]) == 0, "blocked start cell"
    assert m.count_paths([[0, 0], [0, 1]]) == 0, "blocked end cell"


def test_open_grid_matches_binomial():
    for rows in range(1, 9):
        for cols in range(1, 9):
            got = m.count_paths_open(rows, cols)
            want = math.comb(rows + cols - 2, rows - 1)
            assert got == want, f"count_paths_open({rows}, {cols}) = {got}, expected {want}"


def test_random_grids_against_bottom_up():
    rng = random.Random(1)
    for _ in range(200):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        grid = [[1 if rng.random() < 0.2 else 0 for _ in range(cols)] for _ in range(rows)]
        got = m.count_paths(grid)
        want = reference_paths(grid)
        assert got == want, f"count_paths({grid}) = {got}, expected {want}"


def test_no_stale_cache_between_grids():
    a = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    b = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    assert m.count_paths(a) == 6
    assert m.count_paths(b) == 2, "same size, different obstacles: is a cache from the previous grid being reused?"
    assert m.count_paths(a) == 6


def test_memoized_is_fast():
    start = time.perf_counter()
    got_open = m.count_paths_open(15, 15)
    grid = [[0] * 15 for _ in range(15)]
    grid[3][11] = 1
    got_grid = m.count_paths(grid)
    elapsed = time.perf_counter() - start
    assert got_open == math.comb(28, 14)
    assert got_grid == reference_paths(grid)
    assert elapsed < 0.5, f"took {elapsed:.2f} s on 15 x 15 grids: is the recursion memoized?"


def fast_enough(f, *args):
    """A cheap probe: memoized code answers a 12 x 12 grid in well under a millisecond."""
    start = time.perf_counter()
    f(*args)
    return time.perf_counter() - start < 0.01


def test_large_grid_depth():
    # Without memoization a 100 x 100 grid would run for longer than the age of the universe,
    # so check speed on a small grid first and fail fast instead of hanging.
    assert fast_enough(m.count_paths_open, 12, 12), "count_paths_open is not memoized yet (see test_memoized_is_fast)"
    assert m.count_paths_open(100, 100) == math.comb(198, 99)
    assert fast_enough(m.count_paths, [[0] * 12 for _ in range(12)]), "count_paths is not memoized yet"
    grid = [[0] * 100 for _ in range(100)]
    grid[50][50] = 1
    assert m.count_paths(grid) == reference_paths(grid)
