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
top-down recursion that deep exceeds Python's recursion limit, so convert it to a loop.
"""

from __future__ import annotations


def rob(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
