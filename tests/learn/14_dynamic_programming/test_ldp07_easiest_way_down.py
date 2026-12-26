import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(slope):
    """Try every way down: from each cell, the up to three cells below it."""
    rows, cols = len(slope), len(slope[0])

    def down(r, c):
        if r == rows - 1:
            return slope[r][c]
        return slope[r][c] + min(down(r + 1, nc) for nc in (c - 1, c, c + 1) if 0 <= nc < cols)

    return min(down(0, c) for c in range(cols))


def check(slope):
    got = m.easiest_way_down([row[:] for row in slope])
    want = brute(slope)
    assert got == want, f"easiest_way_down({slope}) returned {got!r}, expected {want!r}"


def test_examples():
    check([[5, 1, 7], [4, 8, 2], [9, 3, 6]])
    check([[4, 2, 9]])
    check([[3], [5]])
    check([[9, 9, 1], [1, 9, 9]])


def test_one_row_and_one_column():
    check([[7]])
    check([[6, 3, 8, 3]])
    check([[2], [0], [4], [1]])


def test_the_left_edge_does_not_wrap_round_to_the_right_edge():
    # in column 0 there is no cell above-left; reading dp[r - 1][-1] would take the 1 at the far right
    check([[9, 9, 1], [1, 9, 9]])
    check([[8, 8, 8, 0], [0, 8, 8, 8], [8, 8, 8, 0]])


def test_the_right_edge():
    check([[1, 9, 9], [9, 9, 1]])
    check([[0, 7], [7, 0], [0, 7]])


def test_the_way_may_end_anywhere_in_the_bottom_row():
    check([[1, 1, 1], [5, 5, 5], [9, 2, 9]])
    check([[3, 3], [1, 8], [0, 6]])


def test_a_cheap_start_is_not_always_best():
    # starting on the 0 leads into the 9s; starting on the 4 costs less in total
    check([[0, 9, 4], [9, 9, 1], [9, 9, 1]])


def test_random_against_every_way_down():
    rng = random.Random(21)
    for _ in range(300):
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        check([[rng.randint(0, 9) for _ in range(cols)] for _ in range(rows)])


def test_large_slope():
    rng = random.Random(5)
    rows, cols = 150, 150
    slope = [[rng.randint(0, 50) for _ in range(cols)] for _ in range(rows)]
    got = m.easiest_way_down([row[:] for row in slope])
    prev = slope[0][:]  # an independent table, with a wall of infinity on both sides
    for r in range(1, rows):
        padded = [float("inf")] + prev + [float("inf")]
        prev = [slope[r][c] + min(padded[c], padded[c + 1], padded[c + 2]) for c in range(cols)]
    assert got == min(prev), f"a slope of {rows} by {cols} cells: got {got!r}, expected {min(prev)}"
