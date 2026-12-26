import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(forest):
    """Decide every cell on its own from the old grid: it burns if it burned, or if it is a tree next to a fire."""
    rows = len(forest)
    out = []
    for r in range(rows):
        row = []
        for c in range(len(forest[r])):
            cell = forest[r][c]
            if cell == "T":
                burning = []
                if r > 0:
                    burning.append(forest[r - 1][c])
                if r < rows - 1:
                    burning.append(forest[r + 1][c])
                if c > 0:
                    burning.append(forest[r][c - 1])
                if c < len(forest[r]) - 1:
                    burning.append(forest[r][c + 1])
                if "F" in burning:
                    cell = "F"
            row.append(cell)
        out.append(row)
    return out


def show(forest):
    return ["".join(row) for row in forest]


def check(rows_as_text):
    forest = [list(row) for row in rows_as_text]
    before = [list(row) for row in forest]
    got = m.fire_step(forest)
    want = brute(before)
    assert forest == before, f"fire_step changed the grid it was given: {show(before)} became {show(forest)}"
    assert isinstance(got, list) and all(isinstance(row, list) for row in got), f"expected a list of lists, got {got!r}"
    assert got == want, f"fire_step({show(before)}) returned {show(got)}, expected {show(want)}"
    assert got is not forest, "return a new grid, not the list that was passed in"
    assert all(a is not b for a, b in zip(got, forest)), "the rows of the result must be new lists, not rows of the input"


def test_examples():
    check(["FTTT"])
    check(["TTT", "TFT", ".TT"])
    check(["F.T"])
    assert m.fire_step([]) == [], "an empty forest stays empty: expected []"


def test_only_old_fires_spread():
    # a chain reaction would burn the whole row, or the whole column, in one step
    check(["FTTTTT"])
    check(["TTTTTF"])
    check(["F", "T", "T", "T"])
    check(["T", "T", "T", "F"])
    check(["TTT", "TTT", "TTF"])


def test_fire_does_not_jump_across_the_grid():
    # an index of -1 would read from the far side
    check(["F.T"])
    check(["T.F"])
    check(["F", ".", "T"])
    check(["T", ".", "F"])
    check(["F..", "...", "..T"])
    check(["FT.", "...", "T.T"])


def test_diagonal_neighbors_do_not_count():
    check(["F.", ".T"])
    check([".T", "F."])
    check(["T.T", ".F.", "T.T"])


def test_ground_and_fire_stay_as_they_are():
    check(["...", ".F.", "..."])
    check(["FFF", "FFF"])
    check(["TTT", "TTT"])
    check(["."])
    check(["F"])
    check(["T"])


def test_several_fires_at_once():
    check(["FTF", "TTT", "FTF"])
    check(["TFT", "FTF", "TFT"])
    check(["F.T.F", "TTTTT"])


def test_random_against_cell_by_cell():
    rng = random.Random(8)
    for _ in range(400):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        check(["".join(rng.choice("TTTF.") for _ in range(cols)) for _ in range(rows)])


def test_larger_forest():
    rng = random.Random(9)
    check(["".join(rng.choice("TTTTTTF.") for _ in range(150)) for _ in range(150)])
