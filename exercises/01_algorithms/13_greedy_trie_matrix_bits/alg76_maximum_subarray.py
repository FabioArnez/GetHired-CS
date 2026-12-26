"""alg76 · Maximum Subarray (Kadane)  (medium · 15 min)

Pattern: running "best ending here" (Kadane: greedy reset = 1-D DP)   Similar: LeetCode 53
Why it matters: a one-loop algorithm with a real invariant behind it. Interviewers want the
O(n^2) baseline, then the observation "a negative running sum never helps what follows",
then the all-negative edge case handled without special-casing.

Problem
-------
Given a non-empty list of integers `nums`, return the largest sum of a contiguous, non-empty
subarray nums[i:j] (i < j).

Examples
--------
    max_subarray([3, -4, 5, -1, 2, -6, 1])  ->  6      [5, -1, 2]
    max_subarray([5, -9, 6])                ->  6      [6]
    max_subarray([3, -1, 4])                ->  6      the whole list
    max_subarray([-3, -1, -2])              ->  -1     all negative: the best single element

Constraints
-----------
1 <= len(nums) <= 10^5, -10^4 <= nums[i] <= 10^4.

Aim for
-------
O(n) time, O(1) extra space, one pass.
"""

from __future__ import annotations


def max_subarray(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
