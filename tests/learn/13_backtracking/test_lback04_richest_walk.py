import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(grid):
    """Every walk, grown one cell at a time on a stack: (cell, the cells used so far, the points so far)."""
    rows, cols = len(grid), len(grid[0])
    best = 0
    stack = [(r, c, frozenset([(r, c)]), grid[r][c]) for r in range(rows) for c in range(cols) if grid[r][c] != 0]
    while stack:
        r, c, used, points = stack.pop()
        best = max(best, points)
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 0 and (nr, nc) not in used:
                stack.append((nr, nc, used | {(nr, nc)}, points + grid[nr][nc]))
    return best


def show(grid):
    return "[" + ", ".join(str(row) for row in grid) + "]"


def check(grid):
    want = brute(grid)
    before = copy.deepcopy(grid)
    got = m.best_walk(grid)
    assert got == want, f"best_walk({show(before)}) returned {got!r}, expected {want!r}"
    assert grid == before, f"best_walk changed the grid from {show(before)} to {show(grid)}: put back every cell you mark"


def test_examples():
    check([[1, 0, 7], [2, 0, 6], [3, 4, 5]])
    check([[0, 4, 0], [3, 2, 9], [0, 8, 0]])
    check([[5]])
    check([[0, 0], [0, 0]])


def test_one_row_and_one_column():
    check([[1, 2, 3]])
    check([[4, 0, 9, 1]])
    check([[2], [7], [0], [3]])


def test_no_diagonal_steps():
    check([[5, 0], [0, 6]])
    check([[0, 3, 0], [3, 0, 3], [0, 3, 0]])


def test_a_walk_cannot_take_every_branch():
    # the region holds 26 points, the best walk only 19
    check([[0, 4, 0], [3, 2, 9], [0, 8, 0]])
    check([[1, 1, 1], [0, 7, 0], [0, 1, 0]])


def test_a_cell_is_needed_by_more_than_one_walk():
    # a walk that enters a dead end must give its cells back, or the best walk is never found
    check([[1, 6, 1], [1, 1, 1]])
    check([[9, 1, 9], [1, 1, 1]])
    check([[5, 1, 1], [0, 0, 1], [7, 1, 1]])


def test_the_richest_neighbour_is_not_always_the_way():
    check([[1, 6, 1], [1, 1, 1]])
    check([[2, 9], [3, 1]])
    check([[1, 8, 1, 1], [1, 0, 0, 1], [1, 1, 1, 1]])


def test_all_zeros_and_single_cells():
    check([[0]])
    check([[0, 0, 0]])
    check([[7]])
    check([[0, 7], [0, 0]])


def test_random_grids():
    rng = random.Random(47)
    for _ in range(200):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        check([[rng.choice([0, 0, 1, 2, 3, 5, 8]) for _ in range(cols)] for _ in range(rows)])


def test_grids_without_zeros():
    rng = random.Random(48)
    for rows, cols in ((2, 2), (2, 4), (3, 3), (3, 4), (4, 4)):
        check([[rng.randint(1, 9) for _ in range(cols)] for _ in range(rows)])
