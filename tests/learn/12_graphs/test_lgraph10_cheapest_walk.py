import random

from gymlib.loader import load_for

m = load_for(__file__)


def reference(grid):
    """Without a heap: sweep over all cells again and again until no cost improves."""
    rows, cols = len(grid), len(grid[0])
    best = [[float("inf")] * cols for _ in range(rows)]
    best[0][0] = grid[0][0]
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and best[nr][nc] + grid[r][c] < best[r][c]:
                        best[r][c] = best[nr][nc] + grid[r][c]
                        changed = True
    return best[rows - 1][cols - 1]


def show(grid):
    return "[" + ", ".join(str(row) for row in grid) + "]"


def check(grid):
    given = [list(row) for row in grid]
    got = m.cheapest_walk(given)
    want = reference(grid)
    assert got == want, f"cheapest_walk({show(grid)}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[1, 3], [1, 1]])
    check([[1, 9, 1, 1, 1], [1, 9, 1, 9, 1], [1, 1, 1, 9, 1]])
    check([[7]])
    check([[2, 0, 5]])


def test_first_and_last_cell_are_paid_for():
    check([[4, 1], [1, 6]])
    check([[5]])
    check([[0, 0], [0, 3]])


def test_one_row_or_one_column():
    check([[3, 1, 4, 1, 5]])
    check([[3], [1], [4], [1], [5]])


def test_the_walk_has_to_go_up():
    check([[1, 9, 1, 1, 1], [1, 9, 1, 9, 1], [1, 1, 1, 9, 1]])
    check([[1, 8, 1, 1], [1, 8, 1, 8], [1, 1, 1, 8], [8, 8, 8, 1]])


def test_the_walk_has_to_go_left():
    check([[1, 1, 1, 1], [9, 9, 9, 1], [1, 1, 1, 1], [1, 9, 9, 9], [1, 1, 1, 1]])


def test_cells_that_cost_nothing():
    check([[0, 0, 0], [0, 0, 0]])
    check([[0, 5, 0], [0, 5, 0], [0, 0, 0]])
    check([[2, 0, 9], [9, 0, 0], [9, 9, 1]])


def test_more_cells_can_be_cheaper_than_fewer():
    # straight across costs 1 + 50 + 1; the way round stands on more cells and costs less
    check([[1, 50, 1], [1, 1, 1]])
    check([[1, 1, 1, 1], [20, 20, 20, 1], [1, 1, 1, 1]])


def test_random_grids_against_repeated_sweeps():
    rng = random.Random(31)
    for _ in range(250):
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        top = rng.choice([1, 3, 9, 30])
        check([[rng.randint(0, top) for _ in range(cols)] for _ in range(rows)])


def test_medium_random_grids():
    rng = random.Random(33)
    for _ in range(8):
        check([[rng.randint(0, 20) for _ in range(15)] for _ in range(12)])


def test_large_winding_corridor():
    # rows 0, 2, 4, ... cost 1 everywhere; the rows between them are walls with one gap, at alternating ends
    wall, rows, cols = 10**6, 81, 80
    grid = []
    for r in range(rows):
        if r % 2 == 0:
            grid.append([1] * cols)
        else:
            row = [wall] * cols
            row[cols - 1 if r % 4 == 1 else 0] = 1
            grid.append(row)
    got = m.cheapest_walk(grid)
    want = (rows // 2 + 1) * cols + rows // 2  # every corridor cell and every gap, once
    assert got == want, f"a winding corridor in a grid of {rows} by {cols} cells: expected {want}, got {got!r}"


def test_large_random_grid():
    rng = random.Random(32)
    side = 110
    grid = [[rng.randint(1, 9) for _ in range(side)] for _ in range(side)]
    got = m.cheapest_walk(grid)
    # two checks that need no second search: no walk is cheaper than 2 * side - 1 cells of cost 1,
    # and the walk along the top row and down the last column is one possible walk
    edge_walk = sum(grid[0]) + sum(grid[r][side - 1] for r in range(1, side))
    assert 2 * side - 1 <= got <= edge_walk, (
        f"a random grid of {side} by {side} cells: the answer {got!r} must lie between {2 * side - 1} and {edge_walk}"
    )
    grid[0][0] += 1000
    again = m.cheapest_walk(grid)
    assert again == got + 1000, f"making the first cell 1000 more expensive must add 1000 to the answer {got}, got {again!r}"
