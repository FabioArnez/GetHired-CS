"""alg77 · Jump Game  (medium · 20 min)

Pattern: greedy, track the furthest reachable index               Similar: LeetCode 55
Why it matters: the textbook case where the obvious DP is O(n^2) but one invariant makes it
O(n). Interviewers want you to state the invariant ("the reachable indices always form a
prefix") because that sentence IS the correctness proof.

Problem
-------
You stand on index 0 of a list `nums` of non-negative integers. From index i you may jump
forward to any index i + 1, ..., i + nums[i] (a jump of length 0 is useless). Return True if
the last index can be reached, and False otherwise.

Examples
--------
    can_jump([1, 3, 0, 0, 2])  ->  True      0 -> 1 -> 4 (jumping over the zeros)
    can_jump([2, 1, 0, 3])     ->  False     every route gets stuck on index 2, whose value is 0
    can_jump([0])              ->  True      already at the last index
    can_jump([1, 0, 1])        ->  False

Constraints
-----------
1 <= len(nums) <= 10^5, 0 <= nums[i] <= 10^5.

Aim for
-------
O(n) time and O(1) extra space. (The DP "reachable[j] for every j up to i + nums[i]" is
O(n * max(nums)) and too slow for the large tests.)
"""

from __future__ import annotations


def can_jump(nums: list[int]) -> bool:
    # TODO: your code here
    raise NotImplementedError
