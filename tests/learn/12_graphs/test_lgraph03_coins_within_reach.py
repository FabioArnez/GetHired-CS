import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(grid, r, c):
    """Reference without a stack: sweep over the whole grid again and again until no new cell is reached."""
    rows, cols = len(grid), len(grid[0])
    reached = {(r, c)}
    changed = True
    while changed:
        changed = False
        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == "#" or (i, j) in reached:
                    continue
                if {(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)} & reached:
                    reached.add((i, j))
                    changed = True
    return sum(grid[i][j] == "$" for i, j in reached)


def check(grid, r, c):
    got = m.coins_in_reach(list(grid), r, c)
    want = brute(grid, r, c)
    shown = "\n    ".join(grid)
    assert got == want, f"coins_in_reach on\n    {shown}\nfrom row {r}, column {c} returned {got!r}, expected {want!r}"


def test_examples():
    check(["$.#$", "#.#.", "$.#$"], 0, 1)
    check(["$#.", "#$."], 0, 0)
    check([".", "#", "$"], 0, 0)


def test_coin_on_the_start_cell():
    check(["$"], 0, 0)
    check(["$$", "$$"], 1, 1)
    check(["$#$"], 0, 2)


def test_diagonal_cells_are_not_neighbours():
    check([".#", "#$"], 0, 0)
    check(["$#$", "#.#", "$#$"], 1, 1)


def test_the_map_does_not_wrap_round():
    check([".", "#", "$"], 0, 0)  # row -1 is not the last row
    check([".#$"], 0, 0)  # column -1 is not the last column
    check(["$#."], 0, 2)
    check(["$", "#", "."], 2, 0)


def test_coins_are_open_floor():
    # the explorer walks over a coin cell and goes on
    check([".$$$."], 0, 0)
    check(["$.$", "$#$", "$$$"], 0, 1)


def test_every_cell_is_counted_once():
    # a ring of floor round a rock: the walk meets cells from two sides
    check(["$$$", "$#$", "$$$"], 0, 0)
    check(["....", ".$$.", "...."], 1, 1)


def test_random_against_repeated_sweeps():
    rng = random.Random(21)
    for _ in range(300):
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        grid = ["".join(rng.choice("##..$") for _ in range(cols)) for _ in range(rows)]
        free = [(i, j) for i in range(rows) for j in range(cols) if grid[i][j] != "#"]
        if not free:
            continue
        r, c = rng.choice(free)
        check(grid, r, c)


def test_large_cave():
    size = 300
    grid = ["$" * size for _ in range(size)]
    got = m.coins_in_reach(grid, size // 2, size // 2)
    assert got == size * size, f"an open {size} x {size} cave full of coins: expected {size * size}, got {got!r}"
