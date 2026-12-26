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


def make_grid(rows: int, cols: int, fill) -> list[list]:
    # TODO: your code here
    raise NotImplementedError


def neighbours4(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]:
    # TODO: your code here
    raise NotImplementedError


def neighbours8(r: int, c: int, rows: int, cols: int) -> list[tuple[int, int]]:
    # TODO: your code here
    raise NotImplementedError


def transpose(grid: list[list]) -> list[list]:
    # TODO: your code here
    raise NotImplementedError


def rotate_clockwise(grid: list[list]) -> list[list]:
    # TODO: your code here
    raise NotImplementedError
