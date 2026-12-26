"""alg06 · Product of Array Except Self  (medium · 20 min)

Pattern: prefix and suffix products (two passes)        Similar: LeetCode 238
Why it matters: the prefix/suffix decomposition ("everything to my left" times "everything to
my right") reappears in trapping rain water (alg13), candy distribution and many DP tricks.
The constraints (no division, O(1) extra space) are there to see if you find it.

Problem
-------
Given a list of integers `nums`, return a list `out` of the same length where out[i] is the
product of all elements of nums except nums[i]. Do not use division. Apart from the output
list, use only O(1) extra space. Do not modify `nums`.

Examples
--------
    product_except_self([2, 3, 4, 5])   ->  [60, 40, 30, 24]
    product_except_self([3, 0, 2, 4])   ->  [0, 24, 0, 0]
    product_except_self([-1, 2])        ->  [2, -1]

Constraints
-----------
2 <= len(nums) <= 10^5, -30 <= nums[i] <= 30.

Aim for
-------
O(n) time, two passes, O(1) extra space besides the output (reuse the output as the prefix buffer).
"""

from __future__ import annotations


def product_except_self(nums: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
