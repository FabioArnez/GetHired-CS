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

# >>> HIDE
HINTS = [
    "Asking each open cell \"can you get to the edge?\" means one fill per cell. Turn the question round: which "
    "cells can be reached FROM the edge?",
    "Every open cell on the edge is reachable for certain. Mark all of them and put all of them on the stack "
    "before the loop starts. Then run the ordinary fill once.",
    "A cell (r, c) lies on the edge when `r == 0 or r == rows - 1 or c == 0 or c == cols - 1`.",
    "After the fill, `seen` holds every open cell a visitor can reach. The answer is the number of open cells "
    "minus `len(seen)`.",
]
# <<< HIDE


def sealed_cells(grid: list[str]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])
    seen: set[tuple[int, int]] = set()
    stack: list[tuple[int, int]] = []
    for r in range(rows):  # where the answer is known already: every open cell on the edge
        for c in range(cols):
            on_edge = r == 0 or r == rows - 1 or c == 0 or c == cols - 1
            if on_edge and grid[r][c] == ".":
                seen.add((r, c))
                stack.append((r, c))
    while stack:  # one fill, with many start cells
        r, c = stack.pop()
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "." and (nr, nc) not in seen:
                seen.add((nr, nc))
                stack.append((nr, nc))
    open_cells = sum(row.count(".") for row in grid)
    return open_cells - len(seen)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(rows * cols) time and space. Finding the edge cells is one pass over the grid, the fill takes
#   every cell off the stack at most once, and counting the open cells is one more pass.
# The idea: start from where the answer is already known. "Which cells can reach the edge?" and "which cells can
#   be reached from the edge?" have the same answer here, because a step can always be walked back. The second
#   question needs one fill: put all the starts on the stack at once and the loop does not care how many there are.
# The slow plan, one fill per open cell, repeats the same work again and again: every cell of a big room walks
#   the whole room. On a 300 x 300 plan that is up to 90,000 fills of up to 90,000 cells.
# A grid of strings cannot be changed in place, so `seen` is a separate set here. With a list of lists you could
#   overwrite reached cells instead and count the "." that are left; then say aloud that the input is changed.
# Bugs to expect: forgetting the corners or one of the four sides when collecting the edge cells; testing
#   `grid[nr][nc]` before the bounds, which makes row -1 wrap round to the last row; a recursive fill, which
#   fails on large open plans.
# Follow-ups: "return the sealed cells themselves" (the open cells not in `seen`); "with diagonal steps allowed"
#   (four more pairs in the direction table); "turn every sealed cell into wall" (the same fill, then one pass).
# <<< HIDE
