import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute_shortest(grid):
    """Reference: Bellman-Ford style relaxation until nothing changes (no BFS ordering needed)."""
    n = len(grid)
    INF = float("inf")
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    dist = [[INF] * n for _ in range(n)]
    dist[0][0] = 1
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                if grid[r][c] or dist[r][c] == INF:
                    continue
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and dist[r][c] + 1 < dist[nr][nc]:
                            dist[nr][nc] = dist[r][c] + 1
                            changed = True
    d = dist[n - 1][n - 1]
    return -1 if d == INF else d


def check(grid, want=None):
    if want is None:
        want = brute_shortest(grid)
    got = m.shortest_path_binary_matrix(copy.deepcopy(grid))
    shown = grid if len(grid) <= 10 else f"<{len(grid)}x{len(grid)} grid>"
    assert got == want, f"shortest_path_binary_matrix({shown}) = {got}, expected {want}"


def test_examples():
    check([[0, 1], [1, 0]], 2)
    check([[0, 0, 0], [1, 1, 0], [1, 1, 0]], 4)
    check([[1, 0, 0], [1, 1, 0], [1, 1, 0]], -1)
    check([[0]], 1)


def test_blocked_start_or_end():
    check([[1]], -1)
    check([[0, 0], [0, 1]], -1)


def test_no_path():
    check([[0, 1, 0], [1, 1, 0], [0, 0, 0]], -1)


def test_diagonal_moves_are_shorter():
    n = 6
    check([[0] * n for _ in range(n)], n)  # straight down the diagonal


def test_detour_is_needed():
    grid = [
        [0, 0, 0, 0, 0],
        [1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1],
        [0, 0, 0, 0, 0],
    ]
    check(grid, 13)


def test_random_against_relaxation():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 8)
        p = rng.choice([0.1, 0.25, 0.4])
        grid = [[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)]
        check(grid)


def test_largest_grid():
    rng = random.Random(2)
    n = 100
    grid = [[1 if rng.random() < 0.3 else 0 for _ in range(n)] for _ in range(n)]
    grid[0][0] = grid[n - 1][n - 1] = 0
    check(grid)
