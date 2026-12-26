"""alg68 · House Robber  (medium · 20 min)

Pattern: 1-D DP with a take / skip choice, rolled into two variables   Similar: LeetCode 198
Why it matters: the first DP where the recurrence is a max over CHOICES rather than a sum,
and the canonical example of rolling a table into O(1) memory. It is also a
maximum-weight independent set on a path graph, which is a nice sentence to have ready.

Problem
-------
`nums[i] >= 0` is the value stored in house i of a street. You may pick any set of houses
as long as no two picked houses are adjacent (i and i + 1). Return the largest possible
total value. An empty street gives 0.

Examples
--------
    rob([6, 1, 2, 7])     ->  13     houses 0 and 3
    rob([5, 3, 4, 11, 2]) ->  16     houses 0 and 3
    rob([2, 1, 1, 2])     ->  4      houses 0 and 3 (skipping two in a row can pay off)
    rob([])               ->  0

Constraints
-----------
0 <= len(nums) <= 10^5, 0 <= nums[i] <= 10^4.

Aim for
-------
O(n) time and O(1) extra space, bottom-up. The tests include a street of 10^5 houses: a
top-down recursion that deep {{exceeds Python's recursion limit :: may overflow the call stack}}, so convert it to a loop.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Look at the last house i. Either you take it (then house i - 1 is off limits) or you skip it.",
    "best(i) = best total using houses 0..i-1 only. best(i) = max(best(i - 1), best(i - 2) + nums[i - 1]), "
    "with best(0) = 0 and best(1) = nums[0].",
    "Each step reads only the previous two values: keep two variables and update them in one loop.",
]
# <<< HIDE


def rob(nums: list[int]) -> int:
    # >>> SOLUTION
    # Invariant before processing house i:
    #   prev1 = best total using houses 0..i-1,  prev2 = best total using houses 0..i-2.
    prev2, prev1 = 0, 0
    for x in nums:
        # skip house i (keep prev1) or take it (x plus the best that ends two houses back)
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# From table to two variables:
#   dp = [0] * (n + 1)                   # dp[i] = best using the first i houses
#   dp[1] = nums[0]
#   for i in range(2, n + 1):
#       dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])
#   return dp[n]
# dp[i] depends only on dp[i - 1] and dp[i - 2], so two variables suffice. Keep the table
# version if you must reconstruct WHICH houses: walk back from i = n; if dp[i] != dp[i - 1],
# house i - 1 was taken (record it, jump to i - 2), otherwise move to i - 1.
#
# Complexity: O(n) time, O(1) space.
#
# Common bugs:
#   * Greedy "take every other house" (odd vs even indices): fails on [2, 1, 1, 2] -> 4.
#   * Off-by-one between "best among the first i houses" and "best ending AT house i";
#     pick one definition, say it out loud, and stick to it.
#   * @cache recursion on 10^5 houses: RecursionError. sys.setrecursionlimit is a patch,
#     not a fix (deep recursion can also overflow the C stack and crash the interpreter).
#
# Follow-ups interviewers ask:
#   * Houses in a circle (LeetCode 213)?  First and last are adjacent: answer
#     max(rob(nums[1:]), rob(nums[:-1])) (and nums[0] alone when n == 1).
#   * Houses on a binary tree (LeetCode 337)?  Post-order DFS returning the pair
#     (best if this node is taken, best if skipped): taken = val + skip(l) + skip(r),
#     skipped = max(l) + max(r).
#   * General graph?  Maximum-weight independent set is NP-hard; paths and trees are easy
#     because removing one vertex splits the problem (low treewidth).
# Related: alg67 (same two-variable roll), alg76 (Kadane, another "best so far" DP).
# <<< HIDE
