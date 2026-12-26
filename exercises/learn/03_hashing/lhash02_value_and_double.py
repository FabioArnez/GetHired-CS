"""lhash02 · A Value and Its Double  (easy · 15 min)

Lesson: Have I seen this before? (learn/03_hashing)
Kind: write it yourself.

Problem
-------
Return two positions `[i, j]` with `i < j` such that one of the two values is exactly twice the other
(`nums[i] == 2 * nums[j]` or `nums[j] == 2 * nums[i]`). Return `None` if there is no such pair.

If several pairs qualify, return any one of them.

Examples
--------
    value_and_double([7, 3, 10, 6])   ->  [1, 3]   (6 is twice 3)
    value_and_double([8, 1, 4])       ->  [0, 2]   (8 is twice 4)
    value_and_double([3, 1, 7, 11])   ->  None
    value_and_double([0, 5, 0])       ->  [0, 2]   (0 is twice 0, at two different positions)
    value_and_double([0, 5])          ->  None     (a single 0 is not a pair)

Constraints
-----------
0 <= len(nums) <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n) time, O(n) extra space, one pass.

Similar: LeetCode 1346
"""

from __future__ import annotations


def value_and_double(nums: list[int]) -> list[int] | None:
    # TODO: your code here
    raise NotImplementedError
