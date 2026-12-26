import copy
import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def brute_minutes(grid):
    """Reference: literally simulate minute by minute."""
    g = copy.deepcopy(grid)
    rows, cols = len(g), len(g[0])
    minutes = 0
    while True:
        to_rot = [
            (r, c)
            for r in range(rows)
            for c in range(cols)
            if g[r][c] == 1
            and any(
                0 <= r + dr < rows and 0 <= c + dc < cols and g[r + dr][c + dc] == 2
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
        ]
        if not to_rot:
            break
        for r, c in to_rot:
            g[r][c] = 2
        minutes += 1
    return -1 if any(1 in row for row in g) else minutes


def check(grid, want=None):
    if want is None:
        want = brute_minutes(grid)
    got = m.oranges_rotting(copy.deepcopy(grid))
    shown = grid if len(grid) <= 10 else f"<{len(grid)}x{len(grid[0])} grid>"
    assert got == want, f"oranges_rotting({shown}) = {got}, expected {want}"


def test_examples():
    check([[2, 1, 1], [1, 1, 0], [0, 1, 1]], 4)
    check([[2, 1, 1], [0, 1, 1], [1, 0, 1]], -1)
    check([[0, 2]], 0)


def test_no_fresh_oranges_means_zero_minutes():
    check([[0]], 0)
    check([[2, 2], [0, 2]], 0)


def test_fresh_but_nothing_rotten():
    check([[1]], -1)
    check([[1, 1], [0, 0]], -1)


def test_several_sources_spread_together():
    # From both ends at once: 2 minutes, not 4.
    check([[2, 1, 1, 1, 2]], 2)
    check([[2, 1, 1], [1, 1, 1], [1, 1, 2]], 2)


def test_diagonal_does_not_spread():
    check([[2, 0], [0, 1]], -1)


def test_random_against_simulation():
    rng = random.Random(1)
    for _ in range(300):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        grid = [[rng.choices([0, 1, 2], weights=[2, 6, 1])[0] for _ in range(cols)] for _ in range(rows)]
        check(grid)


def test_large_grid_is_fast():
    # One rotten corner in a 150 x 150 field of fresh oranges: 298 minutes.
    # Rescanning the whole grid every minute takes seconds; a BFS takes ~0.02s.
    n = 150
    grid = [[1] * n for _ in range(n)]
    grid[0][0] = 2
    start = time.perf_counter()
    got = m.oranges_rotting(grid)
    elapsed = time.perf_counter() - start
    assert got == 2 * (n - 1), f"expected {2 * (n - 1)} minutes on the {n}x{n} grid, got {got}"
    assert elapsed < 0.5, f"took {elapsed:.2f}s on a {n}x{n} grid; a multi-source BFS is O(rows * cols)"
    if langs.compiled():
        # A corridor that winds through a 120 x 120 grid: it takes thousands of minutes, one orange in each.
        n = 120
        grid = [[1] * n if r % 2 == 0 else [0] * n for r in range(n)]
        for r in range(1, n, 2):
            grid[r][n - 1 if r % 4 == 1 else 0] = 1
        grid[0][0] = 2
        check(grid, sum(map(sum, grid)) - 2)
