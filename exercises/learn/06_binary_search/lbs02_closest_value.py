"""lbs02 · Closest Value in a Sorted List  (easy · 15 min)

Lesson: Find the boundary: the first position where a test turns true (learn/06_binary_search)
Kind: write it yourself.

Problem
-------
`nums` is a list of integers sorted from small to large. It is not empty, and values may repeat. Return the
value of `nums` that is closest to `x`. If two values are equally close, return the smaller one.

Write the search loop yourself. The list can be long, so do not walk along it: look at about log2(n) of its
values.

Examples
--------
    closest_value([1, 4, 9, 15], 10)   ->  9
    closest_value([1, 4, 9, 15], 4)    ->  4      (x itself is in the list)
    closest_value([1, 4, 9, 15], 12)   ->  9      (9 and 15 are both 3 away: the smaller one)
    closest_value([1, 4, 9, 15], -7)   ->  1      (x is smaller than every value)
    closest_value([1, 4, 9, 15], 99)   ->  15     (x is larger than every value)
    closest_value([5], 5)              ->  5

Constraints
-----------
1 <= len(nums) <= 10^6. Values and `x` are integers and may be negative.

Aim for
-------
O(log n) time, O(1) extra space.
"""

from __future__ import annotations


def closest_value(nums: list[int], x: int) -> int:
    # TODO: your code here
    raise NotImplementedError
