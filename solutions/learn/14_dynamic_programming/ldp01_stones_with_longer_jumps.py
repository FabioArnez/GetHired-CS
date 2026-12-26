"""ldp01 · Stepping Stones with Longer Jumps  (easy · 8 min)

Lesson: From recursion to a table (learn/14_dynamic_programming)
Kind: complete the missing lines. The list and its loop are given.

Problem
-------
`heights[i]` is the height of stone `i`. You start on stone 0 and want to reach the last stone. A jump goes
forward by 1, 2, ... or `k` stones, and costs the difference in height between the stone you leave and the
stone you land on. Return the cheapest total cost of the crossing.

`k` may be larger than the number of stones: then every stone ahead can be reached in one jump.

Examples
--------
    cheapest_crossing([4, 7, 2, 6, 8, 3], 2)  ->  7     0 -> 1 -> 3 -> 5 costs 3 + 1 + 3
    cheapest_crossing([4, 7, 2, 6, 8, 3], 3)  ->  3     0 -> 2 -> 5 costs 2 + 1
    cheapest_crossing([4, 7, 2, 6, 8, 3], 1)  ->  19    every stone, one after the other
    cheapest_crossing([4, 7, 2, 6, 8, 3], 9)  ->  1     one jump from the first stone to the last
    cheapest_crossing([5], 4)                 ->  0     already there

Constraints
-----------
1 <= len(heights) <= 10^4, 1 <= k <= 100, heights are whole numbers from 0 to 10^4.

Aim for
-------
O(n * k) time: n cells, and up to k earlier cells to look at for each. O(n) extra space.

Similar: AtCoder Educational DP Contest, problem B
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The last jump onto stone i came from one of the stones i - 1, i - 2, ..., i - k. Each of them is a candidate.",
    "A candidate that starts j stones back costs dp[i - j] + abs(heights[i] - heights[i - j]). Keep the smallest.",
    "j may not reach back before stone 0: let it run from 1 to min(k, i). In Python dp[-1] would not fail, "
    "it would read the last cell.",
    "The answer is the cell of the last stone, dp[n - 1].",
]
# <<< HIDE


def cheapest_crossing(heights: list[int], k: int) -> int:
    n = len(heights)
    dp = [0] * n  # 1. what a cell means: dp[i] is the cheapest cost of getting from stone 0 to stone i
    # 3. where it starts: dp[0] = 0 is there already, you stand on stone 0 for nothing
    for i in range(1, n):  # 4. the order: left to right
        # 2. which earlier cells it needs: the last jump came from one of the k stones before stone i
        #    (fewer near the start). Set dp[i] to the cheapest of those ways.
        # >>> SOLUTION
        best = dp[i - 1] + abs(heights[i] - heights[i - 1])
        for j in range(2, min(k, i) + 1):
            cost = dp[i - j] + abs(heights[i] - heights[i - j])
            if cost < best:
                best = cost
        dp[i] = best
        # <<< SOLUTION
    # 5. where the answer is: return it.
    # >>> SOLUTION
    return dp[n - 1]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * k) time (cells times work per cell), O(n) space.
# The twist: the recurrence no longer reads a fixed two cells but up to k of them, so it needs a loop of its
#   own. The five questions do not change: only the answer to "which earlier cells does it need?" does.
# min(k, i) is the guard for the first stones. Without it, dp[i - j] with j > i is a negative index, which
#   Python reads from the end of the list: a wrong cell and no error.
# Space: a cell reads the last k cells, so k values are enough (a deque with maxlen=k), O(k) space.
# With k = 2 this is the lesson's worked example; with k >= n - 1 the answer is never more than
#   abs(heights[-1] - heights[0]), the single long jump.
# Follow-up an interviewer may ask: "what if k is as large as n?" Then every cell looks back at all the
#   cells before it and the cost is O(n^2), which is still fine for a few thousand stones.
# <<< HIDE
