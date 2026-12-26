"""py11 · Memoisation with functools.cache  (easy · 10 min)

Skills: recursion, @functools.cache, closures, hashable arguments      Similar: LeetCode 62, 63
Why it matters: "write the recursion, then add a cache" is the fastest route to a correct
dynamic-programming solution in an interview. You must also know what the cache keys on,
why a list argument breaks it, and when recursion depth becomes a problem.

Problem
-------
Paths move only right or down, one cell at a time, from the top-left cell (0, 0) to the
bottom-right cell (rows - 1, cols - 1).

  * count_paths_open(rows: int, cols: int) -> int
      Number of such paths in an empty rows x cols grid. Write it recursively and memoise it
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

# >>> HIDE
HINTS = [
    "Let ways(r, c) = number of paths from (0, 0) to (r, c). The last move came from above or from "
    "the left: ways(r, c) = ways(r - 1, c) + ways(r, c - 1).",
    "Base cases: outside the grid (r < 0 or c < 0) -> 0, an obstacle -> 0, the start (0, 0) -> 1.",
    "Define the @cache-decorated helper INSIDE count_paths so it can read `grid` from the enclosing "
    "scope and only takes (r, c), which are hashable. A fresh helper per call means a fresh cache per grid.",
]
# <<< HIDE


def count_paths_open(rows: int, cols: int) -> int:
    # >>> SOLUTION
    @cache
    def ways(r: int, c: int) -> int:  # paths from (0, 0) to (r, c)
        if r == 0 or c == 0:
            return 1  # first row or first column: only one straight path
        return ways(r - 1, c) + ways(r, c - 1)

    return ways(rows - 1, cols - 1)
    # <<< SOLUTION


def count_paths(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])

    @cache  # keys on (r, c) only; the grid is read from the closure
    def ways(r: int, c: int) -> int:
        if r < 0 or c < 0 or grid[r][c] == 1:
            return 0  # off the grid or blocked (also covers a blocked start cell)
        if r == 0 and c == 0:
            return 1
        return ways(r - 1, c) + ways(r, c - 1)

    return ways(rows - 1, cols - 1)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(rows * cols) time and memory (one cache entry per cell) and recursion depth
#   O(rows + cols). Without the cache the same (r, c) is recomputed exponentially often:
#   the plain recursion makes 2 * C(rows + cols - 2, rows - 1) - 1 calls (80 million for 15 x 15).
# Why the helper lives inside the function: @cache keys on the arguments, which must be
#   hashable (a list is not: TypeError). Passing tuple(map(tuple, grid)) works but hashes the
#   whole grid on every call. A closure over grid with (r, c) keys is clean, and because the
#   helper is re-created per call, one grid's answers never leak into another's.
#   A module-level @cache function reading a global grid is the classic stale-cache bug.
# Recursion limit: default ~1000 frames (sys.getrecursionlimit()). A 600 x 600 grid needs
#   depth ~1200 -> RecursionError. Options: sys.setrecursionlimit (and a bigger thread stack
#   for very deep recursion), or rewrite bottom-up:
#       dp = [0] * cols; dp[0] = 1
#       for r in range(rows):
#           for c in range(cols):
#               if grid[r][c]: dp[c] = 0
#               elif c: dp[c] += dp[c - 1]
#   which is O(cols) memory. Interviewers often ask for this "space-optimised" version next.
# Closed form for the open grid: math.comb(rows + cols - 2, rows - 1) (choose which moves
#   are "down"). Good to mention as a sanity check.
# @cache vs @lru_cache(maxsize=None): identical (cache is 3.9+ shorthand). f.cache_clear()
#   resets; f.cache_info() shows hits and misses.
# Follow-ups: minimum path sum (same recurrence with min and +), paths with at most k
#   obstacle removals (state becomes (r, c, k)), and all the 12_dynamic_programming group.
# <<< HIDE
