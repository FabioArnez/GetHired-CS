"""alg28 · Minimum of a Rotated Sorted Array  (medium · 20 min)

Pattern: "first True" binary search against the last element        Similar: LeetCode 153
Why it matters: finding a rotation point or a change point with O(log n) probes. The problem is
short, so the interviewer listens for the reasoning: which comparison splits the array into a
False...False True...True pattern? (Answer: nums[i] <= nums[-1].)

Problem
-------
`nums` holds distinct integers that were sorted in increasing order and then rotated by an
unknown amount (possibly 0), e.g. [1, 2, 3, 4, 5] -> [3, 4, 5, 1, 2]. Return the minimum value.

Examples
--------
    find_min([3, 4, 5, 1, 2])        ->  1
    find_min([4, 5, 6, 7, 0, 1, 2])  ->  0
    find_min([11, 13, 15, 17])       ->  11     not rotated
    find_min([2, 1])                 ->  1

Constraints
-----------
1 <= len(nums) <= 10^6, all values distinct.

Aim for
-------
O(log n) time, O(1) extra space. min(nums) is the O(n) baseline to mention, not the answer.
"""

from __future__ import annotations


def find_min(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
