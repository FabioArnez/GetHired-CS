"""alg58 · Shortest Path in a Binary Matrix  (medium · 25 min)

Pattern: BFS shortest path on an unweighted grid (8 directions)   Similar: LeetCode 1091
Why it matters: BFS is THE shortest-path algorithm when every move costs the same. Grid
path planning (occupancy grids for robots and drones) is a natural setting, and the
interview checks the details: 8 neighbours, blocked start/goal, counting cells vs moves,
and marking cells as visited at the right moment.

Problem
-------
Implement `shortest_path_binary_matrix(grid: list[list[int]]) -> int` for an n x n grid of
0s (free) and 1s (blocked). A path goes from the top-left cell (0, 0) to the bottom-right
cell (n - 1, n - 1) through free cells only, moving to any of the 8 neighbouring cells
(horizontal, vertical or diagonal) at each step.

Return the LENGTH of the shortest such path, measured as the number of cells it visits,
including both the start and the end cell. Return -1 if no path exists (including when the
start or the end cell is blocked). You may modify `grid`.

Examples
--------
    shortest_path_binary_matrix([[0, 1],
                                 [1, 0]])        ->  2      # one diagonal step
    shortest_path_binary_matrix([[0, 0, 0],
                                 [1, 1, 0],
                                 [1, 1, 0]])     ->  4
    shortest_path_binary_matrix([[1, 0, 0],
                                 [1, 1, 0],
                                 [1, 1, 0]])     ->  -1     # the start is blocked
    shortest_path_binary_matrix([[0]])           ->  1

Constraints
-----------
1 <= n <= 100.

Aim for
-------
O(n^2) time and space: each cell is visited at most once.
"""

from __future__ import annotations

from collections import deque

# >>> HIDE
HINTS = [
    "All moves cost the same. Which traversal visits cells in order of their distance from the "
    "start? (A DFS finds A path, not the shortest one.)",
    "BFS from (0, 0) with the distance stored per cell. The first time the queue reaches "
    "(n - 1, n - 1), its distance is the answer. Check first that start and end are free.",
    "dist[0][0] = 1; the queue starts with (0, 0). Pop (r, c); for dr in (-1, 0, 1) and dc in (-1, "
    "0, 1): if the neighbour is inside, free and unvisited, set its dist = dist[r][c] + 1 (mark it "
    "NOW) and push it.",
]
# <<< HIDE


def shortest_path_binary_matrix(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    n = len(grid)
    if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
        return -1
    dist = [[0] * n for _ in range(n)]  # 0 = not reached yet; otherwise path length in cells
    dist[0][0] = 1  # the path to the start visits one cell
    queue = deque([(0, 0)])
    while queue:
        r, c = queue.popleft()
        if r == n - 1 and c == n - 1:
            return dist[r][c]  # BFS pops cells in order of distance: the first arrival is shortest
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):  # (0, 0) is skipped automatically: dist[r][c] != 0
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0 and dist[nr][nc] == 0:
                    dist[nr][nc] = dist[r][c] + 1  # mark when pushing: never queued twice
                    queue.append((nr, nc))
    return -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time (each cell is queued at most once and has 8 neighbours), O(n^2) space.
#
# Why BFS is correct: the queue holds cells in non-decreasing order of distance (all cells at
# distance d are dequeued before any at distance d + 1), so the first time a cell is reached,
# it is reached by a shortest path. This holds only when all edges have the same cost.
#
# Pitfalls:
#   * 4 neighbours instead of 8: fails [[0, 1], [1, 0]].
#   * Counting moves instead of cells: the answer for [[0]] is 1, not 0.
#   * Not checking grid[0][0] and grid[n-1][n-1] first: [[1]] must give -1.
#   * Marking visited when POPPING: still correct, but the same cell can be queued up to 8 times,
#     which makes the queue much larger on open grids. Mark when pushing.
#   * DFS with backtracking: correct only if it explores every path (exponential).
#
# Follow-ups interviewers like:
#   * Moves have different costs (diagonal = sqrt(2), terrain costs)? Dijkstra (alg59).
#   * Faster in practice on big maps? A* with an admissible heuristic: here the Chebyshev
#     distance max(|dr|, |dc|) to the goal never overestimates the remaining number of steps.
#   * Bidirectional BFS from both ends (see alg61 Notes) roughly square-roots the explored area.
#   * Return the path itself? Store parent[cell] when you first reach it and walk back from the goal.
# Related: alg57 (BFS by level, multi-source), alg59 (weighted shortest paths), alg61 (BFS on an
# implicit graph of words).
# <<< HIDE
