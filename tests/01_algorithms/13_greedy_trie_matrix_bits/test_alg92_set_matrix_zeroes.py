import random

from gymlib.loader import load_for

m = load_for(__file__)


def copy_grid(matrix):
    return [list(row) for row in matrix]  # a deep copy for a list of lists of ints


def reference(matrix):
    """A NEW matrix in which every row and column holding an original 0 is cleared (two sets)."""
    rows = {r for r, row in enumerate(matrix) for x in row if x == 0}
    cols = {c for row in matrix for c, x in enumerate(row) if x == 0}
    return [[0 if r in rows or c in cols else x for c, x in enumerate(row)] for r, row in enumerate(matrix)]


def show(matrix):
    return "\n".join(" ".join(f"{x:3}" for x in row) for row in matrix)


def check(matrix, want=None):
    before = copy_grid(matrix)
    if want is None:
        want = reference(before)
    row_ids = [id(row) for row in matrix]
    result = m.set_zeroes(matrix)
    assert result is None, f"set_zeroes must return None (it works in place), got {result!r}"
    if matrix != want:
        if len(before) * len(before[0]) <= 64:
            raise AssertionError(
                f"after set_zeroes, the matrix is\n{show(matrix)}\nexpected\n{show(want)}\nfrom\n{show(before)}"
            )
        if len(matrix) != len(want) or any(len(a) != len(b) for a, b in zip(matrix, want)):
            raise AssertionError(f"set_zeroes changed the shape of the {len(before)} x {len(before[0])} matrix")
        r, c = next((r, c) for r, (a, b) in enumerate(zip(matrix, want)) for c in range(len(b)) if a[c] != b[c])
        raise AssertionError(
            f"{len(before)} x {len(before[0])} matrix: cell [{r}][{c}] is {matrix[r][c]}, expected {want[r][c]} "
            f"(originally {before[r][c]})"
        )
    assert [id(row) for row in matrix] == row_ids, (
        "set_zeroes must modify the given row lists in place, not replace them with new lists"
    )


def test_examples():
    check([[5, 1, 2], [3, 0, 4], [6, 7, 8]], [[5, 0, 2], [0, 0, 0], [6, 0, 8]])
    check([[1, 2, 3, 4], [0, 5, 6, 7], [8, 9, 1, 0]], [[0, 2, 3, 0], [0, 0, 0, 0], [0, 0, 0, 0]])


def test_one_by_one():
    check([[0]], [[0]])
    check([[7]], [[7]])
    check([[-3]], [[-3]])


def test_single_row_and_single_column():
    check([[4, 0, 6, 1]], [[0, 0, 0, 0]])
    check([[4, 5, 6, 1]], [[4, 5, 6, 1]])
    check([[0, 5, 6]], [[0, 0, 0]])
    check([[4], [0], [6]], [[0], [0], [0]])
    check([[4], [5], [6]], [[4], [5], [6]])
    check([[4], [5], [0]], [[0], [0], [0]])


def test_zero_in_the_top_left_corner():
    # Only row 0 and column 0 are cleared: the corner must not wipe the whole matrix.
    check([[0, 1, 2], [3, 4, 5], [6, 7, 8]], [[0, 0, 0], [0, 4, 5], [0, 7, 8]])


def test_zeros_only_in_the_first_row_or_column():
    # A 0 in row 0 (not at the corner) must not clear column 0, and vice versa.
    check([[1, 0, 3], [4, 5, 6], [7, 8, 9]], [[0, 0, 0], [4, 0, 6], [7, 0, 9]])
    check([[1, 2, 3], [0, 5, 6], [7, 8, 9]], [[0, 2, 3], [0, 0, 0], [0, 8, 9]])
    check([[1, 2, 0], [4, 5, 6], [7, 8, 9]])
    check([[1, 2, 3], [4, 5, 6], [0, 8, 9]])
    check([[1, 0, 3, 4], [0, 6, 7, 8], [9, 1, 2, 3]])  # one in each, away from the corner


def test_no_zeros_and_all_zeros():
    check([[1, 2, 3], [4, 5, 6]], [[1, 2, 3], [4, 5, 6]])
    check([[0, 0], [0, 0], [0, 0]], [[0, 0], [0, 0], [0, 0]])


def test_zeros_do_not_cascade():
    # Clearing while scanning turns this whole matrix into zeros.
    check([[1, 2, 3, 4], [5, 0, 7, 8], [9, 1, 2, 3], [4, 5, 6, 7]])
    check([[0, 2, 3], [4, 5, 6], [7, 8, 9], [1, 2, 3]])


def test_random_against_reference():
    rng = random.Random(92)
    for _ in range(300):
        R, C = rng.randint(1, 8), rng.randint(1, 8)
        p_zero = rng.choice([0.0, 0.05, 0.1, 0.2])
        matrix = [
            [0 if rng.random() < p_zero else rng.choice([-1, 1]) * rng.randint(1, 9) for _ in range(C)]
            for _ in range(R)
        ]
        check(matrix)


def test_in_place_returns_none():
    matrix = [[1, 2, 3], [4, 0, 6]]
    rows = list(matrix)
    result = m.set_zeroes(matrix)
    assert result is None, f"set_zeroes must return None, got {result!r}"
    assert all(a is b for a, b in zip(matrix, rows)), "the rows must be the same list objects as before"
    assert rows == [[1, 0, 3], [0, 0, 0]], f"the original row lists hold {rows}, expected [[1, 0, 3], [0, 0, 0]]"


def test_large_matrix():
    rng = random.Random(93)
    R, C = 500, 500
    matrix = [[rng.randint(1, 1000) for _ in range(C)] for _ in range(R)]
    for r, c in [(0, 0), (0, 17), (250, 0), (499, 499)] + [(rng.randrange(R), rng.randrange(C)) for _ in range(6)]:
        matrix[r][c] = 0
    check(matrix)
