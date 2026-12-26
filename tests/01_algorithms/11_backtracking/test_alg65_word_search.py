import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)

BOARD = [
    ["c", "a", "t"],
    ["x", "r", "s"],
    ["b", "o", "t"],
]


def reference(board, word):
    """Independent DFS that keeps a set of visited coordinates and never touches the board."""
    rows, cols = len(board), len(board[0])

    def go(r, c, k, seen):
        if board[r][c] != word[k]:
            return False
        if k == len(word) - 1:
            return True
        seen = seen | {(r, c)}
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and go(nr, nc, k + 1, seen):
                return True
        return False

    return any(go(r, c, 0, frozenset()) for r in range(rows) for c in range(cols))


def check(board, word, want=None):
    before = copy.deepcopy(board)
    got = m.exist(board, word)
    if want is None:
        want = reference(before, word)
    grid = "\n".join(" ".join(row) for row in before)
    assert got == want, f"exist(board, {word!r}) = {got}, expected {want} for the board\n{grid}"
    assert board == before, (
        f"after exist(board, {word!r}) the board was left modified:\n"
        + "\n".join(" ".join(row) for row in board)
        + "\n(restore every cell you mark, also when you return True early)"
    )


def test_examples():
    check(BOARD, "cat", True)
    check(BOARD, "cars", True)
    check(BOARD, "carts", False)
    check(BOARD, "tsr", True)
    check(BOARD, "robot", False)
    check([["a", "b"]], "aba", False)


def test_cells_cannot_be_reused():
    check([["a"]], "a", True)
    check([["a"]], "aa", False)
    check([["a", "a"]], "aaa", False)
    check([["a", "a"], ["a", "a"]], "aaaa", True)
    check([["a", "a"], ["a", "a"]], "aaaaa", False)


def test_no_diagonal_moves():
    check([["a", "x"], ["x", "b"]], "ab", False)


def test_board_restored_after_success_and_failure():
    board = [list("abce"), list("sfcs"), list("adee")]
    for word in ["abcced", "see", "abcb", "fcsec", "zzz", "adfsa"]:
        check(board, word)


def random_path_word(board, rng, length):
    """A word that is spelled by some valid path on the board (so positives are common)."""
    rows, cols = len(board), len(board[0])
    r, c = rng.randrange(rows), rng.randrange(cols)
    seen, letters = {(r, c)}, [board[r][c]]
    for _ in range(length - 1):
        options = [
            (nr, nc)
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
        ]
        if not options:
            break
        r, c = rng.choice(options)
        seen.add((r, c))
        letters.append(board[r][c])
    return "".join(letters)


def test_random_against_reference():
    rng = random.Random(5)
    for _ in range(300):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        alphabet = "ab" if rng.random() < 0.5 else "abc"
        board = [[rng.choice(alphabet) for _ in range(cols)] for _ in range(rows)]
        if rng.random() < 0.5:
            word = random_path_word(board, rng, rng.randint(1, 8))
            if rng.random() < 0.5:  # a small change often turns a positive into a negative
                i = rng.randrange(len(word))
                word = word[:i] + rng.choice(alphabet) + word[i + 1 :]
        else:
            word = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 7)))
        check(board, word)
