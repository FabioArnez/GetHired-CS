"""lwin03 · Longest Stretch With At Most k Zeros  (easy · 10 min)

Lesson: A window that grows and shrinks (learn/04_two_pointers_windows)
Kind: complete the missing lines. The loop and the record step are given.

Problem
-------
Return the length of the longest stretch of consecutive values of `nums` that contains at most `k` zeros
(`k >= 0`). The values that are not zero may be anything, and any number of them is allowed.

Examples
--------
    longest_few_zeros([1, 0, 3, 0, 0, 2, 5], 1)   ->  3     (1, 0, 3 or 0, 2, 5)
    longest_few_zeros([1, 0, 3, 0, 0, 2, 5], 2)   ->  5     (3, 0, 0, 2, 5)
    longest_few_zeros([0, 0, 4, 4, 0], 0)         ->  2     (4, 4: no zero is allowed)
    longest_few_zeros([0, 0], 0)                  ->  0     (every stretch of one or more values holds a zero)
    longest_few_zeros([6, 7], 5)                  ->  2     (the whole list)
    longest_few_zeros([], 3)                      ->  0

Aim for
-------
O(n) time and O(1) extra space. Each position enters the window once and leaves it at most once.

Similar: LeetCode 1004
"""

from __future__ import annotations


def longest_few_zeros(nums: list[int], k: int) -> int:
    left = 0
    zeros = 0  # the window state: how many zeros are inside nums[left..right]
    best = 0
    for right in range(len(nums)):
        # 1. grow: take nums[right] into the window state
        # TODO: your code here
        raise NotImplementedError
        # 2. shrink: while the window holds more than k zeros, take nums[left] out and move left
        # TODO: your code here
        raise NotImplementedError
        # 3. record: the window is valid again, and it is the longest valid one that ends at right
        best = max(best, right - left + 1)
    return best
