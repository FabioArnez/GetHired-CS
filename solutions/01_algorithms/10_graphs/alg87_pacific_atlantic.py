"""alg87 · Pacific Atlantic Water Flow  (medium · 30 min)

Pattern: reverse multi-source search (uphill from each ocean), then intersect   Similar: LeetCode 417
Why it matters: "which cells can reach a target set?" is answered by ONE search that starts
from the targets and walks the edges backwards, instead of one search per cell. The same
reversal gives drainage basins on elevation maps, "can this state reach a goal?" sets in
planning, and backward reachability in model checking.

Problem
-------
Implement `pacific_atlantic(heights: list[list[int]]) -> list[list[int]]`. `heights` is an
R x C grid (R, C >= 1) of land heights. The Pacific Ocean lies along the top edge and the
left edge of the grid; the Atlantic Ocean lies along the bottom edge and the right edge.
So every cell in the top row or the left column borders the Pacific, and every cell in the
bottom row or the right column borders the Atlantic (a corner cell can border both).

Rain water on a cell can move to any of its 4 neighbours (up, down, left, right) whose
height is LESS THAN OR EQUAL TO the current cell's height, and from there onwards by the
same rule. Water on a cell that borders an ocean can flow into that ocean.

Return the coordinates [r, c] of every cell from which water can reach BOTH oceans, in any
order (the tests sort your answer). Do NOT modify `heights`.

Examples
--------
    pacific_atlantic([[1, 2],
                      [4, 3]])        ->  [[0, 1], [1, 0], [1, 1]]
        # 1 at [0, 0] borders the Pacific, but both its neighbours are higher.
    pacific_atlantic([[3, 3, 3],
                      [3, 1, 3],
                      [3, 3, 3]])     ->  every cell except [1, 1]
        # the 1 in the middle is a pit: water there cannot go anywhere.
    pacific_atlantic([[7]])           ->  [[0, 0]]

Constraints
-----------
1 <= R, C <= 200; 0 <= heights[r][c] <= 10^5. Large flat regions are allowed, so a
recursive search can go ~40_000 calls deep: use an explicit stack or a queue.

Aim for
-------
O(R * C) time and extra space. Searching downhill from every cell separately is
O((R * C)^2) in the worst case.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Searching downhill from every cell repeats the same work over and over. Turn the question "
    "around: starting from the ocean, which cells could have sent water to it?",
    "Water goes from a cell to a neighbour that is not higher. Backwards, from the ocean you may "
    "step from a cell to a neighbour that is NOT LOWER. One search from all Pacific border cells "
    "at once finds every cell that drains to the Pacific; the same for the Atlantic.",
    "reach(sources): seen grid + stack seeded with all the border cells of one ocean; pop (r, c), "
    "push each unseen in-bounds neighbour with heights[nr][nc] >= heights[r][c] (mark it on push). "
    "Answer: the cells seen by both searches.",
]
# <<< HIDE


def pacific_atlantic(heights: list[list[int]]) -> list[list[int]]:
    # >>> SOLUTION
    rows, cols = len(heights), len(heights[0])

    def reachable(sources: list[tuple[int, int]]) -> list[list[bool]]:
        """All cells whose water can reach one of `sources`: a multi-source search UPHILL."""
        seen = [[False] * cols for _ in range(rows)]
        stack: list[tuple[int, int]] = []
        for r, c in sources:
            if not seen[r][c]:  # the corner cells appear twice in the border lists
                seen[r][c] = True
                stack.append((r, c))
        while stack:  # explicit stack: a flat 200 x 200 grid would overflow a recursive DFS
            r, c = stack.pop()
            h = heights[r][c]
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                # Reverse edge: water could flow nr,nc -> r,c iff heights[nr][nc] >= h.
                if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc] and heights[nr][nc] >= h:
                    seen[nr][nc] = True  # mark on push: each cell enters the stack at most once
                    stack.append((nr, nc))
        return seen

    pacific = reachable([(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)])
    atlantic = reachable([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)])
    return [[r, c] for r in range(rows) for c in range(cols) if pacific[r][c] and atlantic[r][c]]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(R * C) time and space. Each of the two searches pushes every cell at most once
#   and looks at 4 neighbours; the final scan is O(R * C).
#
# Why the per-cell search is O((R * C)^2): from each of the R * C cells you may explore a large
# part of the grid. On a ramp heights[r][c] = r + c, water from (r, c) can reach the whole
# rectangle [0..r] x [0..c] but never the Atlantic (unless it starts on the bottom row or the
# right column), so a per-cell search explores sum (r + 1)(c + 1) ~ (R * C)^2 / 4 cells:
# ~4 * 10^8 for 200 x 200. Early exit when both oceans are found does not help there.
#
# The reversal: "can water get from x to the ocean?" is reachability in the flow graph
# (x -> y when y is a neighbour with height <= x's). Reversing every edge, it is "can the ocean
# reach x?", and ONE multi-source search from all the ocean's border cells answers it for
# every cell at once. In the reversed graph you step to neighbours that are >= the current
# height: uphill or level.
#
# Plateaus (equal heights): water flows both ways between equal neighbours, so the flow graph
# has cycles. A visited grid handles that; there is no need to treat ties specially, as long as
# the comparison is >= (with > the all-equal grid would report only the border cells).
#
# Pitfalls:
#   * Using > instead of >= (or <= in the wrong direction): plateaus break.
#   * Recursive DFS: on a flat 200 x 200 grid it goes tens of thousands of calls deep and raises
#     RecursionError. Raising sys.setrecursionlimit is a band-aid; an explicit stack or a deque
#     is the robust fix.
#   * Seeding only the four corners, or only the top row for the Pacific: the left column
#     borders the Pacific too.
#   * Forgetting 1 x N and N x 1 grids: every cell there borders both oceans.
#
# Follow-ups interviewers like:
#   * BFS or DFS? Either: only reachability matters, not distances.
#   * Three or more oceans / k target sets? One reverse search per target set, intersect: O(k R C).
#   * Return only the count? Same algorithm, count instead of collecting.
#   * Water that flows only strictly downhill? Change >= to > in the reverse search.
# Related: alg57 (multi-source BFS from all the rotten oranges), alg54 (grid flood fill with
# an explicit stack), alg58 (BFS on a grid).
# <<< HIDE
