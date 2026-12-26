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


def cheapest_crossing(heights: list[int], k: int) -> int:
    n = len(heights)
    dp = [0] * n  # 1. what a cell means: dp[i] is the cheapest cost of getting from stone 0 to stone i
    # 3. where it starts: dp[0] = 0 is there already, you stand on stone 0 for nothing
    for i in range(1, n):  # 4. the order: left to right
        # 2. which earlier cells it needs: the last jump came from one of the k stones before stone i
        #    (fewer near the start). Set dp[i] to the cheapest of those ways.
        # TODO: your code here
        raise NotImplementedError
    # 5. where the answer is: return it.
    # TODO: your code here
    raise NotImplementedError
