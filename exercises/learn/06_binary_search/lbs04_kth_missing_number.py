"""lbs04 · The k-th Missing Number  (medium · 20 min)

Lesson: Not plainly sorted: which half can go? (learn/06_binary_search)
Kind: write it yourself.

Problem
-------
`nums` is a list of different positive integers, sorted from small to large. Count upwards from 1: some positive
integers are not in the list. Return the `k`-th of them, where k >= 1.

The number you are looking for is not in the list, so there is no value to search for. Find a question about
one position of the list whose answers switch once, and work out the answer from the place where they switch.

Examples
--------
    kth_missing([2, 3, 4, 7, 11], 1)   ->  1      (missing: 1, 5, 6, 8, 9, 10, 12, ...)
    kth_missing([2, 3, 4, 7, 11], 5)   ->  9
    kth_missing([2, 3, 4, 7, 11], 7)   ->  12     (beyond the last value of the list)
    kth_missing([1, 2, 3, 4], 2)       ->  6      (missing: 5, 6, 7, ...)
    kth_missing([], 3)                 ->  3

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= nums[i] <= 10^9, 1 <= k <= 10^9.

Aim for
-------
O(log n) time, O(1) extra space. Counting upwards from 1 can take a billion steps, and walking along the list
is O(n): do neither.

Similar: LeetCode 1539
"""

from __future__ import annotations


def kth_missing(nums: list[int], k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
