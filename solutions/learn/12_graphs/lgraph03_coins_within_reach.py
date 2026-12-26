"""lgraph03 · Coins Within Reach  (easy · 8 min)

Lesson: Grids are graphs: flood fill (learn/12_graphs)
Kind: complete the missing lines. The loop is given.

Problem
-------
`grid` is the map of a cave, a list of strings of equal length: `"#"` is rock, `"."` is open floor and `"$"` is
open floor with a coin on it. An explorer starts on the cell in row `r`, column `c`, which is not rock, and
moves one cell up, down, left or right at a time: never onto rock, never diagonally, never off the map.

Return the number of coins the explorer can collect: the number of `"$"` cells among the cells that can be
reached. A coin on the start cell counts.

Examples
--------
    coins_in_reach(["$.#$",
                    "#.#.",
                    "$.#$"], 0, 1)    ->  2     (the two coins on the right lie behind rock)
    coins_in_reach(["$#.",
                    "#$."], 0, 0)     ->  1     (the second coin is only diagonally next to the start)
    coins_in_reach([".",
                    "#",
                    "$"], 0, 0)       ->  0     (above row 0 there is nothing: the map does not wrap round)

Aim for
-------
O(rows * cols) time and space: every cell is taken off the stack at most once.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The first gap handles the cell that was taken off the stack: look at `grid[r][c]`.",
    "`if grid[r][c] == \"$\": coins += 1`. Counting here, where a cell is taken, counts every reached cell once.",
    "The second gap is three tests on the neighbour (nr, nc), in this order: is it inside the grid, is it not "
    "rock, is it new? The order matters: `grid[nr][nc]` must not be read for a cell outside.",
    "`if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != \"#\" and (nr, nc) not in seen:` then "
    "`seen.add((nr, nc))` and `stack.append((nr, nc))`.",
]
# <<< HIDE


def coins_in_reach(grid: list[str], r: int, c: int) -> int:
    rows, cols = len(grid), len(grid[0])
    seen = {(r, c)}  # start: marked, and on the stack
    stack = [(r, c)]
    coins = 0
    while stack:
        r, c = stack.pop()  # take a cell
        # Count the coin, if this cell has one.
        # >>> SOLUTION
        if grid[r][c] == "$":
            coins += 1
        # <<< SOLUTION
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:  # 1. step in each direction
            nr, nc = r + dr, c + dc
            # 2. inside the grid?  3. not rock?  4. new?  Then mark the cell and put it on the stack.
            # >>> SOLUTION
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))
                stack.append((nr, nc))
            # <<< SOLUTION
    return coins


# >>> HIDE
# Notes
# -----
# Complexity: O(rows * cols) time and space. A cell is marked when it is put on the stack, so it gets there
#   once, and each cell that is taken looks at four neighbours.
# The twists: the answer is not the region itself but something counted inside it, and "open" now means two
#   characters. Testing `!= "#"` covers both; testing `== "."` would treat a coin as a wall.
# Count where a cell is taken off the stack (or where it is marked): both happen once per cell. Counting inside
#   the direction loop without the `seen` test would count a coin once for every neighbour that looks at it.
# The bounds test comes first for a reason. `and` stops at the first test that fails, so `grid[nr][nc]` is never
#   read for a cell outside. Without the test, row -1 would be the last row (the third example would find the
#   coin through the "top" of the map) and column `cols` would raise IndexError.
# <<< HIDE
