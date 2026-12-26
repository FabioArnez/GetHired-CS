"""alg57 · Rotting Oranges  (medium · 25 min)

Pattern: multi-source BFS by level on a grid                     Similar: LeetCode 994
Why it matters: many sources spreading at the same speed is one BFS that starts with ALL
of them in the queue: distance transforms of occupancy maps, fire/contamination spread,
"distance to the nearest obstacle" for robot planning. Counting BFS levels as time steps
is the other half of the idea.

Problem
-------
Implement `oranges_rotting(grid: list[list[int]]) -> int`. Each cell is 0 (empty), 1 (a
fresh orange) or 2 (a rotten orange). Every minute, each fresh orange that is 4-directionally
adjacent (up, down, left, right) to a rotten orange becomes rotten. Return the number of
minutes until no fresh orange is left, or -1 if some fresh orange can never rot. If there
are no fresh oranges at the start, the answer is 0. You may modify `grid`.

Examples
--------
    oranges_rotting([[2, 1, 1],
                     [1, 1, 0],
                     [0, 1, 1]])    ->  4
    oranges_rotting([[2, 1, 1],
                     [0, 1, 1],
                     [1, 0, 1]])    ->  -1     # the bottom-left orange is cut off
    oranges_rotting([[0, 2]])       ->  0

Constraints
-----------
1 <= rows, cols <= 200.

Aim for
-------
O(rows * cols) time. Simulating minute by minute with a full scan of the grid each minute
is O((rows * cols)^2) in the worst case.
"""

from __future__ import annotations

from collections import deque

# >>> HIDE
HINTS = [
    "Simulating minute by minute works but rescans the whole grid every minute. Which cells can "
    "change in the next minute? Only the neighbours of the oranges that rotted in this minute.",
    "Put EVERY initially rotten orange in one queue (a multi-source BFS). Process the queue level "
    "by level: one level = one minute. Count the fresh oranges so you know when to stop and "
    "whether some were never reached.",
    "fresh = count of 1s; queue = all 2s; minutes = 0; while queue and fresh: minutes += 1; "
    "for _ in range(len(queue)): pop, rot each fresh neighbour (set it to 2, fresh -= 1, push it). "
    "Return minutes if fresh == 0 else -1.",
]
# <<< HIDE


def oranges_rotting(grid: list[list[int]]) -> int:
    # >>> SOLUTION
    rows, cols = len(grid), len(grid[0])
    state = [row[:] for row in grid]  # work on a copy (allowed to modify, but it is cheap and polite)
    queue: deque[tuple[int, int]] = deque()
    fresh = 0
    for r in range(rows):
        for c in range(cols):
            if state[r][c] == 2:
                queue.append((r, c))  # every rotten orange is a source at minute 0
            elif state[r][c] == 1:
                fresh += 1

    minutes = 0
    while queue and fresh:  # stop as soon as nothing is left to rot (no extra, empty minute)
        minutes += 1
        for _ in range(len(queue)):  # exactly the oranges that rotted during the previous minute
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and state[nr][nc] == 1:
                    state[nr][nc] = 2  # rot it now, so it is never queued twice
                    fresh -= 1
                    queue.append((nr, nc))
    return minutes if fresh == 0 else -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(R * C) time and space: every cell is queued at most once.
#
# Why multi-source: BFS from a set S of sources computes, for every cell, the distance to the
# NEAREST source, exactly as if you added a virtual super-source connected to all of S. The
# answer is the largest such distance over the fresh oranges (or -1 if one is unreachable).
#
# Pitfalls:
#   * Running a separate BFS from each rotten orange and combining: correct only if you take the
#     minimum per cell, and O(k * R * C).
#   * Off-by-one on minutes: `while queue:` with minutes += 1 per level counts one extra (empty)
#     minute after the last orange rots. Stop when fresh == 0, or return max(0, levels - 1).
#   * Rotting an orange when it is POPPED instead of when it is pushed: the same orange can be
#     queued by two neighbours in the same minute.
#   * Forgetting the "no fresh oranges at all" case (answer 0 even if there is no rotten orange).
#
# Follow-ups interviewers like:
#   * Distance from every cell to the nearest 0 (LeetCode 542, "01 Matrix")? Multi-source BFS
#     from all zeros; this is a discrete distance transform.
#   * Walls and gates (LeetCode 286)? Multi-source BFS from all gates.
#   * Different spread speeds or costs per cell? Then it is Dijkstra (alg59), not BFS.
# Related: alg40 (BFS by level on a tree), alg54 (grid traversal), alg58 (single-source grid BFS).
# <<< HIDE
