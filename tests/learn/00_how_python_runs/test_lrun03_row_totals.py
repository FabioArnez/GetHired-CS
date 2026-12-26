import random

from gymlib.loader import load_for

m = load_for(__file__)


def expected(rows):
    return [list(row) + [sum(row)] for row in rows]


def check_add(rows):
    grid = [list(row) for row in rows]  # the caller's grid
    row_objects = list(grid)
    m.add_totals(grid)
    call = f"add_totals(grid) with grid = {rows}"
    want = expected(rows)
    assert grid == want, f"{call}: afterwards the caller's grid is {grid}, expected {want}"
    same = len(grid) == len(row_objects) and all(a is b for a, b in zip(grid, row_objects))
    assert same, f"{call}: the grid must keep its own row objects (change each row in place, do not replace it)"


def check_with(rows):
    grid = [list(row) for row in rows]  # the caller's grid
    row_objects = list(grid)
    got = m.with_totals(grid)
    call = f"with_totals({rows})"
    want = expected(rows)
    assert got == want, f"{call} returned {got!r}, expected {want}"
    assert grid == rows, f"{call} changed the caller's grid: it is now {grid}, and it must stay {rows}"
    assert all(a is b for a, b in zip(grid, row_objects)), f"{call} replaced rows of the caller's grid"
    assert got is not grid, f"{call} returned the caller's own grid object, expected a new list"
    shared = [k for k, row in enumerate(got) if any(row is old for old in row_objects)]
    assert not shared, f"{call}: row(s) {shared} of the result are the caller's own row objects, expected new lists"


def test_examples_in_place():
    check_add([[1, 2], [5]])
    check_add([[4, 4, 4]])


def test_examples_new_grid():
    check_with([[1, 2], [5]])
    check_with([[]])


def test_in_place_keeps_the_row_objects():
    check_add([[1], [2], [3]])
    check_add([[0, 0], [9, -9]])


def test_new_grid_leaves_the_input_alone():
    check_with([[1], [2], [3]])
    check_with([[7, 7], [7, 7]])


def test_empty_rows_and_empty_grid():
    # an empty row has total 0; an empty grid has no rows to work on
    check_add([[], [3]])
    check_add([])
    check_with([[], [3]])
    check_with([])


def test_negative_values():
    check_add([[-1, -2], [5, -5]])
    check_with([[-1, -2], [5, -5]])


def test_random_grids():
    rng = random.Random(21)
    for _ in range(200):
        rows = [[rng.randint(-4, 4) for _ in range(rng.randint(0, 4))] for _ in range(rng.randint(1, 4))]
        check_add(rows)
        check_with(rows)
