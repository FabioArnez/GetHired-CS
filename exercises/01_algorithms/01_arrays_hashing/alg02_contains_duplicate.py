"""alg02 · Contains Duplicate  (easy · 10 min)

Pattern: hash set membership, early exit          Similar: LeetCode 217
Why it matters: the smallest possible "trade memory for time" problem. What is being tested is
whether you list the options (nested loops, sorting, a set) with their costs, pick one for a
reason, and mention the space trade-off without being asked.

Problem
-------
Given a list of integers `nums`, return True if some value appears at least twice, and False
if all values are distinct. Do not modify `nums`.

Examples
--------
    contains_duplicate([4, 1, 7, 1])   ->  True
    contains_duplicate([4, 1, 7])      ->  False
    contains_duplicate([])             ->  False

Constraints
-----------
0 <= len(nums) <= 10^5, -10^9 <= nums[i] <= 10^9.

Aim for
-------
O(n) time and O(n) extra space, stopping at the first repeat. Be ready to give the
O(n log n) time / O(1) extra space alternative.
"""

from __future__ import annotations


def contains_duplicate(nums: list[int]) -> bool:
    # TODO: your code here
    raise NotImplementedError
