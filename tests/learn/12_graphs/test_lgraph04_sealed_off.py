import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(grid):
    """Reference without a stack: sweep over the whole grid again and again until no new cell is reached."""
    rows, cols = len(grid), len(grid[0])
    reached = set()
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "." or (r, c) in reached:
                    continue
                on_edge = r in (0, rows - 1) or c in (0, cols - 1)
                if on_edge or {(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} & reached:
                    reached.add((r, c))
                    changed = True
    return sum(row.count(".") for row in grid) - len(reached)


def check(grid):
    given = list(grid)
    got = m.sealed_cells(given)
    want = brute(grid)
    shown = "\n    ".join(grid)
    assert got == want, f"sealed_cells on\n    {shown}\nreturned {got!r}, expected {want!r}"
    assert given == list(grid), "the grid must not be changed"


def test_examples():
    check(["#####", "#..#.", "#.##.", "#####"])
    check(["#.#", "#.#", "###"])
    check(["###", "#.#", "###"])
    check(["...", ".#.", "..."])
    check(["#.#", ".#.", "#.#"])


def test_single_row_single_column_single_cell():
    check(["."])
    check(["#"])
    check([".#.#."])
    check([".", "#", "."])


def test_all_four_sides_let_visitors_in():
    for plan in (
        ["#.###", "#.#.#", "#####"],  # a door in the top wall
        ["#####", "#.#.#", "###.#"],  # in the bottom wall
        ["#####", "..#.#", "#####"],  # in the left wall
        ["#####", "#.#..", "#####"],  # in the right wall
    ):
        check(plan)


def test_diagonal_cells_are_not_connected():
    check(["#####", "#.#.#", "##.##", "#.#.#", "#####"])
    check(["####", "#.##", "##..", "####"])


def test_several_sealed_rooms_and_a_winding_corridor():
    check(["#######", "#.#...#", "#.#.#.#", "###.#.#", "#...#.#", "#######"])
    check(["#######", "#.....#", "#.###.#", "#.#.#.#", "#.###.#", "#.....#", "###.###"])
    check(["#######", "#.....#", "#.###.#", "#.#.#.#", "#.###.#", "#.....#", "#######"])


def test_no_walls_and_no_floor():
    check(["....", "....", "...."])
    check(["###", "###"])


def test_random_against_repeated_sweeps():
    rng = random.Random(31)
    for _ in range(300):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        grid = ["".join(rng.choice("##...") for _ in range(cols)) for _ in range(rows)]
        check(grid)


def test_large_plan_with_one_fill():
    size = 240
    # a ring of open cells on the edge, a ring of wall inside it, and one large sealed hall in the middle
    grid = ["." * size, "." + "#" * (size - 2) + "."]
    grid += [".#" + "." * (size - 4) + "#." for _ in range(size - 4)]
    grid += ["." + "#" * (size - 2) + ".", "." * size]
    got = m.sealed_cells(grid)
    want = (size - 4) * (size - 4)
    assert got == want, f"a sealed hall of {size - 4} x {size - 4} cells: expected {want}, got {got!r}"
    # the same plan with one door in the inner wall: the hall is open now
    grid[1] = ".#" + "." + "#" * (size - 4) + "."
    got = m.sealed_cells(grid)
    assert got == 0, f"with a door in the inner wall every open cell can be reached: expected 0, got {got!r}"
