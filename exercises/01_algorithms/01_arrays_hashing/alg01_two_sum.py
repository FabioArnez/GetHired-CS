"""alg01 · Two Sum  (easy · 15 min)

Pattern: hash map (value -> index)          Similar: LeetCode 1
Why it matters: the warm-up of countless loops. The real test is whether you state the
O(n^2) brute force, then trade memory for time with a dictionary, out loud.

Problem
-------
Given a list of integers `nums` and an integer `target`, return the indices `[i, j]`
with `i < j` such that `nums[i] + nums[j] == target`. Exactly one valid pair exists.
You may not use the same element twice (but equal values at different indices are fine).

Examples
--------
    two_sum([2, 7, 11, 15], 9)   ->  [0, 1]
    two_sum([3, 2, 4], 6)        ->  [1, 2]
    two_sum([3, 3], 6)           ->  [0, 1]

Constraints
-----------
2 <= len(nums) <= 10^5, values and target fit in a 64-bit int.

Aim for
-------
O(n) time, O(n) extra space, one pass.
"""

from __future__ import annotations


def two_sum(nums: list[int], target: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
