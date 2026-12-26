import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def rotated(matrix):
    """Reference: a NEW matrix rotated 90 degrees clockwise."""
    return [list(r) for r in zip(*matrix[::-1])]


def show(matrix):
    return "\n".join(" ".join(f"{x:3}" for x in row) for row in matrix)


def check(matrix):
    before = copy.deepcopy(matrix)
    outer_id, row_ids = id(matrix), {id(r) for r in matrix}
    result = m.rotate(matrix)
    assert result is None, f"rotate must return None (it works in place), got {result!r}"
    want = rotated(before)
    assert matrix == want, f"after rotate, the matrix is\n{show(matrix)}\nexpected\n{show(want)}\nfrom\n{show(before)}"
    assert id(matrix) == outer_id, "rotate must modify the given list, not rebind a new one"
    assert {id(r) for r in matrix} == row_ids, (
        "rotate must reuse the original row lists (O(1) extra memory), not build new rows"
    )


def test_examples():
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    check([[1, 2], [3, 4]])


def test_example_values_are_exact():
    mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    m.rotate(mat)
    assert mat == [[7, 4, 1], [8, 5, 2], [9, 6, 3]], (
        f"expected a CLOCKWISE rotation [[7, 4, 1], [8, 5, 2], [9, 6, 3]], got {mat}"
    )


def test_tiny_matrices():
    check([])
    check([[42]])


def test_sizes_up_to_seven():
    rng = random.Random(29)
    for n in range(2, 8):
        check([[rng.randint(-99, 99) for _ in range(n)] for _ in range(n)])


def test_four_rotations_are_the_identity():
    n = 6
    mat = [[r * n + c for c in range(n)] for r in range(n)]
    original = copy.deepcopy(mat)
    for _ in range(4):
        m.rotate(mat)
    assert mat == original, "rotating four times should give back the original matrix"


def test_large_matrix():
    n = 50
    check([[r * n + c for c in range(n)] for r in range(n)])
