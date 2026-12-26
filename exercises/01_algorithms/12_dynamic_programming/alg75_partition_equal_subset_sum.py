"""alg75 · Partition Equal Subset Sum  (medium · 30 min)

Pattern: 0/1 knapsack, boolean DP over reachable sums             Similar: LeetCode 416
Why it matters: the entry point to the knapsack family. The key moves are reducing the
question to "is there a subset summing to total / 2?", and the loop direction that makes
each item usable at most once. The follow-up (a bitset in one big integer) is a nice
systems-flavoured trick.

Problem
-------
Given a list `nums` of positive integers, return True if it can be split into two groups
(every element in exactly one group) whose sums are equal, and False otherwise.

Examples
--------
    can_partition([3, 1, 4, 2, 2])  ->  True      4 + 2 = 3 + 1 + 2 = 6
    can_partition([2, 3, 7])        ->  False     total 12, but no subset sums to 6
    can_partition([1, 3])           ->  False     (using 1 twice would be cheating)
    can_partition([5, 5])           ->  True

Constraints
-----------
1 <= len(nums) <= 200, 1 <= nums[i] <= 100.

Aim for
-------
O(n * S) time and O(S) space, where S = sum(nums) / 2 (pseudo-polynomial). Checking all
2^n subsets does not finish for n = 100.
"""

from __future__ import annotations


def can_partition(nums: list[int]) -> bool:
    # TODO: your code here
    raise NotImplementedError
