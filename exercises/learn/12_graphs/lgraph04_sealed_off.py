"""lgraph04 · Sealed Off From the Edge  (medium · 15 min)

Lesson: Grids are graphs: flood fill (learn/12_graphs)
Kind: write it yourself.

Problem
-------
`grid` is the floor plan of a ruin seen from above, a list of strings of equal length: `"#"` is wall and `"."`
is open floor. A visitor walks one cell up, down, left or right at a time, over open floor only, and can step
into the ruin at any open cell on the edge of the grid (the first or last row, the first or last column).

Return the number of open cells that a visitor can never reach: the open cells that are not connected to any
open cell on the edge.

Examples
--------
    sealed_cells(["#####",
                  "#..#.",
                  "#.##.",
                  "#####"])      ->  3     (the room of three cells; the two cells on the right edge are reachable)
    sealed_cells(["#.#",
                  "#.#",
                  "###"])        ->  0     (the middle cell is joined to the edge cell above it)
    sealed_cells(["###",
                  "#.#",
                  "###"])        ->  1
    sealed_cells(["...",
                  ".#.",
                  "..."])        ->  0     (every open cell lies on the edge)
    sealed_cells(["#.#",
                  ".#.",
                  "#.#"])        ->  0

Constraints
-----------
1 <= rows, cols <= 300. Open regions can be large, so a recursive fill would need more waiting calls than
Python allows (about 1000): keep the cells that wait in a stack of your own.

Aim for
-------
O(rows * cols) time and space, with ONE fill. Starting a separate fill from every open cell to see whether it
gets to the edge is O((rows * cols)^2) in the worst case.

Similar: LeetCode 1020
"""

from __future__ import annotations


def sealed_cells(grid: list[str]) -> int:
    # TODO: your code here
    raise NotImplementedError
