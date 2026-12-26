import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def peel(matrix):
    """Reference: take the top row, rotate the rest counter-clockwise, repeat."""
    out, rest = [], [list(r) for r in matrix if r]
    while rest:
        out += rest[0]
        rest = [list(r) for r in zip(*rest[1:])][::-1]
    return out


def check(matrix, want=None):
    before = copy.deepcopy(matrix)
    if want is None:
        want = peel(before)
    got = m.spiral_order(matrix)
    assert got == want, f"spiral_order({before}) = {got}, expected {want}"
    assert matrix == before, "spiral_order must not modify the matrix"


def grid(rows, cols):
    return [[r * cols + c + 1 for c in range(cols)] for r in range(rows)]


def test_examples():
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3, 6, 9, 8, 7, 4, 5])
    check([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7])
    check([[1, 2, 3]], [1, 2, 3])
    check([[1], [2], [3]], [1, 2, 3])


def test_empty_and_single():
    check([], [])
    check([[]], [])
    check([[5]], [5])


def test_single_row_and_column_inside_a_spiral():
    # After one lap, a 3 x 5 matrix leaves a single middle ROW; a 5 x 3 leaves a single COLUMN.
    check(grid(3, 5))
    check(grid(5, 3))
    check(grid(2, 6))
    check(grid(6, 2))
    check(grid(1, 7))
    check(grid(7, 1))


def test_all_shapes_up_to_seven():
    for rows in range(1, 8):
        for cols in range(1, 8):
            check(grid(rows, cols))


def test_every_element_exactly_once_with_repeated_values():
    rng = random.Random(30)
    for _ in range(50):
        rows, cols = rng.randint(1, 9), rng.randint(1, 9)
        mat = [[rng.randint(0, 3) for _ in range(cols)] for _ in range(rows)]
        check(mat)


def test_large():
    check(grid(20, 17))
