import copy
import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_both_oceans(heights):
    """Reference: from EVERY cell, search downhill (to neighbours <= current) and note which
    ocean borders the search touches. O((R * C)^2), fine for small grids."""
    rows, cols = len(heights), len(heights[0])
    out = []
    for r0 in range(rows):
        for c0 in range(cols):
            pacific = atlantic = False
            seen, stack = {(r0, c0)}, [(r0, c0)]
            while stack:
                r, c = stack.pop()
                pacific |= r == 0 or c == 0
                atlantic |= r == rows - 1 or c == cols - 1
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and (nr, nc) not in seen
                        and heights[nr][nc] <= heights[r][c]
                    ):
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            if pacific and atlantic:
                out.append([r0, c0])
    return out


def check(heights, want=None):
    if want is None:
        want = brute_both_oceans(heights)
    got = sorted(list(p) for p in m.pacific_atlantic(copy.deepcopy(heights)))
    want = sorted(list(p) for p in want)
    small = len(heights) <= 10 and len(heights[0]) <= 10
    shown = heights if small else f"<{len(heights)}x{len(heights[0])} grid>"
    if len(want) <= 30 and len(got) <= 30:
        assert got == want, f"pacific_atlantic({shown}) = {got}, expected {want} (both sorted)"
    else:
        g, w = set(map(tuple, got)), set(map(tuple, want))
        assert got == want, (
            f"pacific_atlantic({shown}) returned {len(got)} cells ({len(g)} distinct), expected {len(want)}; "
            f"missing e.g. {sorted(w - g)[:5]}, wrong e.g. {sorted(g - w)[:5]}"
        )


def all_cells(rows, cols):
    return [[r, c] for r in range(rows) for c in range(cols)]


def test_examples():
    check([[1, 2], [4, 3]], [[0, 1], [1, 0], [1, 1]])
    check([[3, 3, 3], [3, 1, 3], [3, 3, 3]], [p for p in all_cells(3, 3) if p != [1, 1]])
    check([[7]], [[0, 0]])


def test_single_row_and_single_column():
    # Every cell of a 1 x N or N x 1 grid borders both oceans.
    check([[5, 1, 4, 2, 3]], all_cells(1, 5))
    check([[5], [1], [4], [2], [3]], all_cells(5, 1))


def test_flat_grid_every_cell_qualifies():
    check([[4] * 5 for _ in range(4)], all_cells(4, 5))


def test_plateau_carries_water_across():
    # The 5s form a plateau joining the top-left border (Pacific) and the bottom-right
    # border (Atlantic); the 9s are walls and the 1s are pits.
    heights = [
        [9, 5, 9, 9],
        [9, 5, 5, 9],
        [1, 9, 5, 5],
        [1, 1, 9, 9],
    ]
    check(heights)


def test_heights_are_not_modified():
    heights = [[1, 2, 2, 3], [3, 2, 3, 4], [2, 4, 5, 3], [6, 7, 1, 4]]
    before = copy.deepcopy(heights)
    m.pacific_atlantic(heights)
    assert heights == before, "pacific_atlantic modified `heights`: keep your own visited grids instead"


def test_random_small_grids_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        top = rng.choice([1, 2, 3, 6])  # small value ranges make plenty of plateaus
        check([[rng.randint(0, top) for _ in range(cols)] for _ in range(rows)])


def test_large_flat_grid_needs_no_deep_recursion():
    # Every cell qualifies. A recursive DFS from the border goes tens of thousands of calls
    # deep (RecursionError), and a search from every cell is 40_000 searches of 40_000 cells.
    n = 200
    heights = [[1] * n for _ in range(n)]
    start = time.perf_counter()
    check(heights, all_cells(n, n))
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0, f"took {elapsed:.2f}s on a flat {n}x{n} grid; two reverse searches need ~0.1s"


def test_large_ramps_are_fast():
    # heights = r + c: water runs up/left only, so every cell reaches the Pacific but only the
    # bottom row and the right column reach the Atlantic. A per-cell search explores the whole
    # rectangle above-left of each cell: ~4 * 10^8 steps in total.
    n = 200
    ramp = [[r + c for c in range(n)] for r in range(n)]
    want = [[r, c] for r in range(n) for c in range(n) if r == n - 1 or c == n - 1]
    start = time.perf_counter()
    check(ramp, want)
    # The mirror image: only the top row and the left column qualify.
    mirror = [[2 * (n - 1) - r - c for c in range(n)] for r in range(n)]
    check(mirror, [[r, c] for r in range(n) for c in range(n) if r == 0 or c == 0])
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0, f"too slow: took {elapsed:.2f}s on two {n}x{n} ramps; two reverse searches each need ~0.1s"
