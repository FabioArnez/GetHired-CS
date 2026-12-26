"""alg10 · Two Sum on a Sorted Array  (medium · 15 min)

Pattern: opposite-end two pointers on sorted input        Similar: LeetCode 167
Why it matters: the canonical two-pointer problem, and the inner loop of 3Sum (alg11). The
point is not the code (six lines) but the correctness argument: why moving a pointer never
skips the answer. Interviewers often ask for that argument explicitly.

Problem
-------
Given a list of integers `nums` sorted in non-decreasing order and an integer `target`, return
the 0-based indices [i, j] with i < j such that nums[i] + nums[j] == target. Exactly one such
pair exists. Use O(1) extra space (no dict, no set).

Examples
--------
    two_sum_sorted([1, 2, 4, 8, 16], 12)   ->  [2, 3]
    two_sum_sorted([-5, -2, 0, 3, 7], 1)   ->  [1, 3]
    two_sum_sorted([2, 2, 3], 4)           ->  [0, 1]

Constraints
-----------
2 <= len(nums) <= 10^5, values and target fit in 64-bit ints.

Aim for
-------
O(n) time, O(1) extra space. Be ready to explain why the two-pointer walk cannot miss the pair.
"""

from __future__ import annotations


def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
