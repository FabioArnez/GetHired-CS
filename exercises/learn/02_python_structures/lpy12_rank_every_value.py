"""lpy12 · Rank Every Value  (easy · 15 min)

Lesson: Sorting and binary search (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
Give every value in `nums` its rank. The smallest value has rank 1, the next larger value has rank 2, and so
on. Equal values share a rank, and no rank is left out. Return the ranks as a new list, in the order of the
original values. Do not change `nums`.

Examples
--------
    ranks([40, 10, 20, 30])   ->  [4, 1, 2, 3]
    ranks([50, 20, 50, 10])   ->  [3, 2, 3, 1]     (both 50s have rank 3)
    ranks([7, 7, 7])          ->  [1, 1, 1]
    ranks([-5, 100, -5, 0])   ->  [1, 3, 1, 2]
    ranks([])                 ->  []

Constraints
-----------
0 <= len(nums) <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n log n) time, O(n) extra space: sort once, then find each value's place without scanning for it.

Similar: LeetCode 1331
"""

from __future__ import annotations


def ranks(nums: list[int]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
