"""py11 · Memoization with functools.cache  (easy · 10 min)

Skills: recursion, @functools.cache, closures, hashable arguments      Similar: LeetCode 62, 63
Why it matters: "write the recursion, then add a cache" is the fastest route to a correct
dynamic-programming solution in an interview. You must also know what the cache keys on,
why a list argument breaks it, and when recursion depth becomes a problem.

Problem
-------
Paths move only right or down, one cell at a time, from the top-left cell (0, 0) to the
bottom-right cell (rows - 1, cols - 1).

  * count_paths_open(rows: int, cols: int) -> int
      Number of such paths in an empty rows x cols grid. Write it recursively and memoize it
      with @functools.cache.
  * count_paths(grid: list[list[int]]) -> int
      The same on a grid where grid[r][c] == 1 is an obstacle that paths may not enter (0 is
      free). If the start or the end cell is an obstacle, the answer is 0. The grid is a list
      of lists (unhashable): think about what the cached function's arguments should be.

Examples
--------
    count_paths_open(2, 2)    ->  2
    count_paths_open(3, 7)    ->  28
    count_paths([[0, 0, 0],
                 [0, 1, 0],
                 [0, 0, 0]])  ->  2
    count_paths([[0, 1],
                 [1, 0]])     ->  0
    count_paths([[1]])        ->  0

Constraints
-----------
1 <= rows, cols <= 100. Recursion depth is at most rows + cols, below Python's default
limit of about 1000.

Aim for
-------
O(rows * cols) time: each cell's answer is computed once. State the recurrence and the base
cases out loud before coding.
"""

from __future__ import annotations

from functools import cache


def count_paths_open(rows: int, cols: int) -> int:
    # TODO: your code here
    raise NotImplementedError


def count_paths(grid: list[list[int]]) -> int:
    # TODO: your code here
    raise NotImplementedError
