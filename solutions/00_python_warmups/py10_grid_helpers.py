"""py10 · Grid Helpers  (easy · 15 min)

Skills: 2-D lists without aliasing, direction tables, bounds checks, zip(*grid)   Similar: LeetCode 48, 867
Why it matters: grids appear everywhere: islands/flood fill (BFS/DFS), path planning on
occupancy maps (UAV and robotics), game boards, images. Every grid solution starts with these
helpers; getting them right once means you can type them in 30 seconds under pressure.

Problem
-------
A grid is a list of rows, each row a list; grid[r][c] is row r, column c. Cells are (r, c) tuples.

  * make_grid(rows: int, cols: int, fill) -> list[list]
      A rows x cols grid filled with `fill`, whose rows are independent lists (changing one
      cell changes only that cell).
  * neighbours4(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]
      The cells directly above, below, left and right of (r, c) that lie inside the grid.
  * neighbours8(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]
      The same, plus the four diagonal cells. Never include (r, c) itself.
  * transpose(grid: list[list]) -> list[list]
      Rows become columns (works for non-square grids; transpose([]) == []).
  * rotate_clockwise(grid: list[list]) -> list[list]
      Rotate 90 degrees clockwise: a rows x cols grid becomes cols x rows.

The order of the neighbour lists does not matter. transpose and rotate_clockwise return new
lists of lists (not tuples) and leave the input unchanged.

Examples
--------
    make_grid(2, 3, 0)               ->  [[0, 0, 0], [0, 0, 0]]
    neighbours4(0, 0, 3, 3)          ->  [(1, 0), (0, 1)]              (any order)
    len(neighbours8(1, 1, 3, 3))     ->  8
    transpose([[1, 2, 3],
               [4, 5, 6]])           ->  [[1, 4], [2, 5], [3, 6]]
    rotate_clockwise([[1, 2, 3],
                      [4, 5, 6]])    ->  [[4, 1], [5, 2], [6, 3]]

Constraints
-----------
1 <= rows, cols <= 1000 (except transpose([])), 0 <= r < rows, 0 <= c < cols.

Aim for
-------
A direction table instead of eight if-statements; zip(*grid) instead of index loops.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "make_grid: [[fill] * cols for _ in range(rows)] builds a NEW row each time; [[fill] * cols] * rows "
    "repeats one row object.",
    "Neighbours: loop over a tuple of (dr, dc) offsets and keep (r + dr, c + dc) when "
    "0 <= r + dr < rows and 0 <= c + dc < cols.",
    "zip(*grid) yields the columns as tuples. Clockwise rotation = transpose of the upside-down grid: "
    "[list(row) for row in zip(*grid[::-1])].",
]
# <<< HIDE


def make_grid(rows: int, cols: int, fill) -> list[list]:
    # >>> SOLUTION
    # The comprehension evaluates [fill] * cols once PER ROW, so rows are distinct objects.
    return [[fill] * cols for _ in range(rows)]
    # <<< SOLUTION


def neighbours4(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]:
    # >>> SOLUTION
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
    return [(r + dr, c + dc) for dr, dc in dirs if 0 <= r + dr < rows and 0 <= c + dc < cols]
    # <<< SOLUTION


def neighbours8(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]:
    # >>> SOLUTION
    return [
        (r + dr, c + dc)
        for dr in (-1, 0, 1)
        for dc in (-1, 0, 1)
        if (dr, dc) != (0, 0) and 0 <= r + dr < rows and 0 <= c + dc < cols
    ]
    # <<< SOLUTION


def transpose(grid: list[list]) -> list[list]:
    # >>> SOLUTION
    # zip(*grid) passes each row as a separate argument; the i-th tuple holds column i.
    return [list(col) for col in zip(*grid)]
    # <<< SOLUTION


def rotate_clockwise(grid: list[list]) -> list[list]:
    # >>> SOLUTION
    # Flip upside down, then transpose: new[c][rows - 1 - r] == old[r][c].
    return [list(row) for row in zip(*grid[::-1])]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The aliasing pitfall: g = [[0] * 3] * 2 makes a list holding the SAME row twice, so
#   g[0][0] = 1 also changes g[1][0]. [0] * 3 is fine because ints are immutable; the outer
#   * copies references, not rows. Same trap: [[]] * n, dict.fromkeys(keys, []).
# Bounds: Python's negative indices wrap around (grid[-1] is the last row), so a missing
#   bounds check does not crash: it silently reads the wrong cell. Always check 0 <= r < rows.
# Rotations with zip:
#   clockwise:         zip(*grid[::-1])
#   counter-clockwise: zip(*grid) then reverse the rows: [list(r) for r in zip(*grid)][::-1]
#   180 degrees:       [row[::-1] for row in grid[::-1]]
# In-place rotation of an n x n matrix in O(1) extra space (LeetCode 48): transpose in place
#   (swap g[i][j] and g[j][i] for j > i), then reverse each row.
# Complexity: O(rows * cols) for make_grid / transpose / rotate; O(1) for the neighbour lists.
# Follow-ups: BFS shortest path on a grid (10_graphs group) uses exactly neighbours4;
#   "number of islands" is a flood fill using it; diagonal moves change BFS distances to
#   Chebyshev distance. numpy equivalents: np.full, arr.T, np.rot90(arr, k=-1).
# <<< HIDE
