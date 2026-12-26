import random

from gymlib.loader import load_for

m = load_for(__file__)


def expected(grid):
    """Build the mirrored matrix as a new one: the value at (r, c) goes to (n - 1 - c, n - 1 - r)."""
    n = len(grid)
    out = [[None] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            out[n - 1 - c][n - 1 - r] = grid[r][c]
    return out


def check(grid):
    work = [list(row) for row in grid]
    row_objects = list(work)
    result = m.mirror_anti_diagonal(work)
    want = expected(grid)
    assert work == want, f"after mirror_anti_diagonal(m) with m = {grid}, m is {work}, expected {want}"
    assert result is None, f"mirror_anti_diagonal changes m in place and returns None, but it returned {result!r}"
    assert all(a is b for a, b in zip(work, row_objects)), "the rows of m must stay the same list objects (swap cells)"


def test_examples():
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    check([[1, 2], [3, 4]])


def test_tiny_matrices():
    check([[5]])
    check([])  # nothing to do; the 2 x 2 above and the 1 x 1 reach the missing lines
    check([[0, 1], [1, 0]])


def test_cells_on_the_line_stay():
    grid = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]
    work = [list(row) for row in grid]
    m.mirror_anti_diagonal(work)
    n = len(grid)
    for r in range(n):
        got, want = work[r][n - 1 - r], grid[r][n - 1 - r]
        assert got == want, f"the cell ({r}, {n - 1 - r}) lies on the anti-diagonal and must keep {want}, got {got}"
    check(grid)


def test_corners_change_places():
    work = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    m.mirror_anti_diagonal(work)
    assert (work[0][0], work[2][2]) == (9, 1), f"the top-left and bottom-right corners must swap, m is {work}"
    assert (work[0][2], work[2][0]) == (3, 7), f"the corners on the anti-diagonal must stay, m is {work}"


def test_mirroring_twice_gives_the_original_back():
    grid = [[3, 1, 4, 1, 5], [9, 2, 6, 5, 3], [5, 8, 9, 7, 9], [3, 2, 3, 8, 4], [6, 2, 6, 4, 3]]
    work = [list(row) for row in grid]
    m.mirror_anti_diagonal(work)
    assert work != grid, "one call must change this 5 x 5 matrix (is every pair swapped twice?)"
    m.mirror_anti_diagonal(work)
    assert work == grid, f"two mirrors in a row must give the original back, got {work}"


def test_random_against_a_new_matrix():
    rng = random.Random(4)
    for _ in range(300):
        n = rng.randint(1, 7)
        check([[rng.randint(0, 9) for _ in range(n)] for _ in range(n)])


def test_all_values_different():
    for n in range(1, 9):
        check([[r * n + c for c in range(n)] for r in range(n)])
