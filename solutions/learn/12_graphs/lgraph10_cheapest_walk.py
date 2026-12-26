"""lgraph10 · Cheapest Walk Across a Grid  (medium · 15 min)

Lesson: Weighted graphs: the cheapest route (learn/12_graphs)
Kind: write it yourself.

Problem
-------
`grid` is a list of rows of whole numbers, none of them negative. Standing on a cell costs the number in it.
A walk starts on the top-left cell and ends on the bottom-right cell, and every step goes to the cell
directly above, below, to the left or to the right. The cost of a walk is the sum of the numbers of all the
cells it stands on, the first and the last included.

Return the smallest cost that a walk can have.

The cheapest walk may have to go up or to the left to get round expensive cells.

Examples
--------
    cheapest_walk([[1, 3],
                   [1, 1]])              ->  3      (down, then right: 1 + 1 + 1)

    cheapest_walk([[1, 9, 1, 1, 1],
                   [1, 9, 1, 9, 1],
                   [1, 1, 1, 9, 1]])     ->  11     (down, along the bottom, UP the middle column,
                                                     along the top, down: eleven cells that cost 1)

    cheapest_walk([[7]])                 ->  7      (the walk is that one cell)
    cheapest_walk([[2, 0, 5]])           ->  7

Constraints
-----------
1 <= rows, columns <= 200, all rows have the same length, 0 <= grid[r][c] <= 10^6.

Aim for
-------
O(R * C * log(R * C)) time for R rows and C columns.

Similar: LeetCode 64 allows only steps to the right and down, which a table solves. Four directions do not
fit a table: no order of filling it works when a walk can turn back.
"""

from __future__ import annotations

# >>> HIDE
import heapq

HINTS = [
    "The grid is a graph, as in the lesson on flood fill: a cell is a node, and its neighbours are the cells "
    "above, below, left and right of it that lie inside the grid. What does it cost to move to a neighbour?",
    "Stepping onto a cell costs the number in that cell, from whichever side you come. The start is not free "
    "either: the walk stands on it, so the first entry of the heap is (grid[0][0], 0, 0).",
    "Keep the best cost known so far for every cell (a grid filled with float('inf') will do), a set of the "
    "settled cells and a heap of (cost, row, column). Pop the smallest entry, skip it if its cell is settled, "
    "and return its cost if the cell is the bottom-right one.",
    "Relax the four neighbours (nr, nc) that are inside the grid: new = cost + grid[nr][nc]; if new is less "
    "than best[nr][nc], write it down and push (new, nr, nc).",
]
# <<< HIDE


def cheapest_walk(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])
    best = [[float("inf")] * cols for _ in range(rows)]  # the best cost known so far for every cell
    best[0][0] = grid[0][0]  # the walk stands on the first cell too
    done: set[tuple[int, int]] = set()  # the settled cells
    heap = [(grid[0][0], 0, 0)]  # (known cost, row, column)
    while heap:
        cost, r, c = heapq.heappop(heap)
        if (r, c) in done:  # a stale entry
            continue
        done.add((r, c))
        if r == rows - 1 and c == cols - 1:  # the target is settled: its cost is final
            return cost
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and cost + grid[nr][nc] < best[nr][nc]:
                best[nr][nc] = cost + grid[nr][nc]  # stepping onto a cell costs that cell's number
                heapq.heappush(heap, (best[nr][nc], nr, nc))
    return best[rows - 1][cols - 1]  # never reached: the last cell can always be reached
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: R * C nodes with at most four edges each. Every edge pushes at most one entry, so the heap
#   holds at most 4 * R * C entries: O(R * C * log(R * C)) time and O(R * C) space.
# The twist: the costs sit on the nodes, not on the edges. Turn them into edge costs by saying that an edge
#   costs what its end cell costs. The start cell is then paid for once, at the beginning.
# The graph is never built. As in the lesson on breadth-first search, a rule makes the neighbours of a cell
#   at the moment they are needed.
# Why not a table, as for walks that only go right and down? A table needs an order in which every cell
#   depends only on cells filled before it. When a walk may turn back, a cell can depend on a cell to its
#   right or below it. Dijkstra's algorithm finds a working order while it runs: the order of cost.
# Why not breadth-first search? It would find the walk with the fewest cells, here always R + C - 1 of them,
#   whatever they cost.
# Follow-ups: return the walk itself (keep came_from[(nr, nc)] = (r, c) at every improvement and walk back
#   from the last cell); allow diagonal steps (eight pairs in the direction list).
# <<< HIDE
