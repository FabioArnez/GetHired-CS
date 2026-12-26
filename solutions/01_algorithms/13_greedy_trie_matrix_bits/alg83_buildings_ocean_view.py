"""alg83 · Buildings With an Ocean View  (medium · 15 min)

Pattern: right-to-left scan with a running maximum                 Similar: LeetCode 1762
Why it matters: "compare each element with everything on one side" is O(n^2) until you notice
that only one summary of that side matters (here: its maximum). Recognizing which summary
suffices, a running max, a monotonic stack, a prefix sum, is a recurring interview skill.

Problem
-------
`heights[i]` is the height of building i in a row of buildings; the ocean lies to the right
of the last building. A building has an ocean view if every building to its right is
strictly shorter than it. Return the indices of all buildings with an ocean view, in
increasing order. (The last building always has a view; an empty row gives [].)

Examples
--------
    ocean_view([5, 1, 4, 2, 3])  ->  [0, 2, 4]
    ocean_view([4, 3, 2, 1])     ->  [0, 1, 2, 3]
    ocean_view([3, 1, 2, 6])     ->  [3]
    ocean_view([2, 2, 2])        ->  [2]          equal height blocks the view

Constraints
-----------
0 <= len(heights) <= 10^5, 1 <= heights[i] <= 10^9.

Aim for
-------
O(n) time, O(1) extra space besides the output.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Building i has a view exactly when it is taller than the TALLEST building to its right.",
    "Scan from right to left and keep the maximum height seen so far.",
    "If heights[i] > running max, record i and update the max. The indices come out in decreasing "
    "order: reverse the list at the end.",
]
# <<< HIDE


def ocean_view(heights: list[int]) -> list[int]:
    # >>> SOLUTION
    out: list[int] = []
    tallest_to_the_right = 0  # heights are >= 1, so 0 means "nothing to the right yet"
    for i in range(len(heights) - 1, -1, -1):
        if heights[i] > tallest_to_the_right:  # strictly taller than everything on its right
            out.append(i)
            tallest_to_the_right = heights[i]
    out.reverse()  # collected right-to-left; the answer wants increasing indices
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space besides the output (O(n) in the worst case, when the
#   heights strictly decrease).
#
# Monotonic-stack variant (scan left to right, useful when buildings arrive as a stream):
#     stack = []
#     for i, h in enumerate(heights):
#         while stack and heights[stack[-1]] <= h:   # i blocks every earlier building not taller
#             stack.pop()
#         stack.append(i)
#     return stack                                   # already in increasing order
#   The stack holds indices of strictly decreasing heights: exactly the current ocean-view set.
#   Each index is pushed and popped at most once: O(n) amortized.
#
# Common bugs:
#   * Using >= instead of >: equal heights block the view ([2, 2, 2] -> [2], not [0, 1, 2]).
#   * Forgetting to reverse (returning [4, 2, 0] for [5, 1, 4, 2, 3]).
#   * Initializing the running max with heights[-1] and then skipping the last building.
#
# Follow-ups interviewers ask:
#   * Ocean on the LEFT?  Scan left to right with the same running max.
#   * Ocean on both sides: which buildings see at least one?  Union of the two scans.
#   * For every building, the next taller building to its right (next greater element)?  The
#     monotonic stack above, recording who pops whom.
#   * Count the buildings visible from the ocean looking inland?  That is the size of the answer.
# Related: alg77 (another one-pass scan with a running extreme), alg76 (Kadane).
# <<< HIDE
