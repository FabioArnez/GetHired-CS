"""lcost03 · Reverse a List In Place  (easy · 8 min)

Lesson: Space, trade-offs and what n allows (learn/01_cost)
Kind: complete the missing lines. The loop and its two indices are given.

Problem
-------
Reverse `nums` in place: after the call, the list that was passed in holds its items in the opposite order.
Do not build a second list. The function returns None.

Examples
--------
    nums = [1, 2, 3, 4]     reverse_in_place(nums)     nums is now [4, 3, 2, 1]
    nums = [7, 8, 9]        reverse_in_place(nums)     nums is now [9, 8, 7]     (the middle item stays)
    nums = [5]              reverse_in_place(nums)     nums is still [5]
    nums = []               reverse_in_place(nums)     nums is still []

Aim for
-------
O(n) time and O(1) extra space: two index variables and nothing else.
"""

from __future__ import annotations


def reverse_in_place(nums: list[int]) -> None:
    i = 0  # 1. one index at each end of the list
    j = len(nums) - 1
    while i < j:  # 2. until the two indices meet
        # 3. swap the items at i and j. No new list: two items change places.
        # TODO: your code here
        raise NotImplementedError
        # 4. move both indices one place towards the middle.
        # TODO: your code here
        raise NotImplementedError
