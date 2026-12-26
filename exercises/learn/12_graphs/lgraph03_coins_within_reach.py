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


def coins_in_reach(grid: list[str], r: int, c: int) -> int:
    rows, cols = len(grid), len(grid[0])
    seen = {(r, c)}  # start: marked, and on the stack
    stack = [(r, c)]
    coins = 0
    while stack:
        r, c = stack.pop()  # take a cell
        # Count the coin, if this cell has one.
        # TODO: your code here
        raise NotImplementedError
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:  # 1. step in each direction
            nr, nc = r + dr, c + dc
            # 2. inside the grid?  3. not rock?  4. new?  Then mark the cell and put it on the stack.
            # TODO: your code here
            raise NotImplementedError
    return coins
