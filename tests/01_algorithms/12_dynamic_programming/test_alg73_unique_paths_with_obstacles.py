import copy
import random
from math import comb

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def brute(grid):
    """Walk every right/down path explicitly (exponential; small grids only)."""
    rows, cols = len(grid), len(grid[0])

    def walk(r, c):
        if r >= rows or c >= cols or grid[r][c] == 1:
            return 0
        if (r, c) == (rows - 1, cols - 1):
            return 1
        return walk(r + 1, c) + walk(r, c + 1)

    return walk(0, 0)


def show(grid):
    return "\n".join(" ".join(map(str, row)) for row in grid)


def check(grid, want=None):
    before = copy.deepcopy(grid)
    if want is None:
        want = brute(before)
    got = m.unique_paths_with_obstacles(grid)
    assert got == want, f"unique_paths_with_obstacles = {got}, expected {want} for the grid\n{show(before)}"
    assert grid == before, "unique_paths_with_obstacles must not modify the grid"


def test_examples():
    check([[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]], 4)
    check([[0, 0], [1, 0]], 1)
    check([[0, 0, 0], [0, 1, 0], [0, 0, 0]])
    check([[0, 0, 0]], 1)
    check([[1]], 0)


def test_single_cell_and_lines():
    check([[0]], 1)
    check([[0], [0], [0]], 1)
    check([[0, 1, 0]], 0)
    check([[0], [1], [0]], 0)


def test_blocked_start_or_goal():
    check([[1, 0], [0, 0]], 0)
    check([[0, 0], [0, 1]], 0)


def test_obstacle_in_first_row_and_column():
    # Cells after an obstacle in the first row/column are unreachable along that edge.
    check([[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]])
    check([[0, 0, 0], [1, 0, 0], [0, 0, 0], [0, 0, 0]])


def test_random_against_brute_force():
    rng = random.Random(18)
    for _ in range(200):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        p = rng.choice([0.0, 0.15, 0.3])
        grid = [[1 if rng.random() < p else 0 for _ in range(cols)] for _ in range(rows)]
        check(grid)


def test_no_obstacles_matches_binomial():
    for rows, cols in [(2, 2), (3, 7), (10, 10), (18, 18), (33, 33)]:  # the last answer has 61 bits
        check([[0] * cols for _ in range(rows)], comb(rows + cols - 2, rows - 1))


@pytest.mark.not_for("cpp", "rust", reason="the answer has more than 64 bits")
def test_a_very_large_count():
    check([[0] * 45 for _ in range(60)], comb(60 + 45 - 2, 59))


def test_large_grid_with_walls():
    # A wall in every tenth row, open only in the last column: all the choice is in the first nine rows, so the
    # count stays small although there are 10^4 cells.
    n = 100
    grid = [[0] * n for _ in range(n)]
    for r in range(9, n, 10):
        grid[r] = [1] * (n - 1) + [0]
    check(grid, comb(8 + n - 1, 8))


@pytest.mark.not_for("cpp", "rust", reason="the answer has more than 64 bits")
def test_large_grid_with_a_wall():
    # A full wall in row 50 except one gap at column 30: every path enters the gap from (49, 30)
    # and leaves it to (51, 30). Count = paths (0,0)->(49,30) times paths (51,30)->(99,99).
    rows, cols, gap = 100, 100, 30
    grid = [[0] * cols for _ in range(rows)]
    grid[50] = [1] * cols
    grid[50][gap] = 0
    want = comb(49 + gap, gap) * comb((rows - 1 - 51) + (cols - 1 - gap), rows - 1 - 51)
    check(grid, want)
