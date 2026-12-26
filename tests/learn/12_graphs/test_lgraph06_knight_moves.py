import random

from gymlib.loader import load_for

m = load_for(__file__)

JUMPS = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))


def slow_table(n, start):
    """Reference without a queue: improve the numbers along every jump until nothing changes."""
    far = n * n + 1
    best = [[far] * n for _ in range(n)]
    best[start[0]][start[1]] = 0
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                for dr, dc in JUMPS:
                    a, b = r + dr, c + dc
                    if 0 <= a < n and 0 <= b < n and best[r][c] + 1 < best[a][b]:
                        best[a][b] = best[r][c] + 1
                        changed = True
    return [[v if v < far else -1 for v in row] for row in best]


def check(n, start, goal, want):
    got = m.knight_moves(n, start, goal)
    assert got == want, f"knight_moves({n}, {start}, {goal}) returned {got!r}, expected {want!r}"


def test_examples():
    check(8, (0, 0), (1, 2), 1)
    check(8, (0, 0), (0, 1), 3)
    check(8, (0, 0), (7, 7), 6)
    check(8, (3, 3), (3, 3), 0)
    check(3, (0, 0), (1, 1), -1)


def test_boards_too_small_to_move():
    check(1, (0, 0), (0, 0), 0)
    check(2, (0, 0), (1, 1), -1)
    check(2, (0, 1), (1, 0), -1)
    check(2, (1, 1), (1, 1), 0)
    check(3, (1, 1), (0, 2), -1)


def test_every_pair_on_small_boards():
    for n in range(1, 6):
        squares = [(r, c) for r in range(n) for c in range(n)]
        for start in squares:
            table = slow_table(n, start)
            for goal in squares:
                check(n, start, goal, table[goal[0]][goal[1]])


def test_random_squares_on_medium_boards():
    rng = random.Random(11)
    for _ in range(12):
        n = rng.randint(6, 12)
        start = (rng.randrange(n), rng.randrange(n))
        table = slow_table(n, start)
        for _ in range(25):
            goal = (rng.randrange(n), rng.randrange(n))
            check(n, start, goal, table[goal[0]][goal[1]])


def test_large_board_each_square_once():
    # values confirmed with the slow reference above
    check(200, (0, 0), (199, 199), 134)
    check(200, (0, 0), (0, 199), 101)
