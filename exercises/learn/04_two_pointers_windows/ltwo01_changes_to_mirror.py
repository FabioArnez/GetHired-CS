"""ltwo01 · Changes Needed to Read the Same Both Ways  (easy · 6 min)

Lesson: Two pointers: close in from both ends (learn/04_two_pointers_windows)
Kind: complete the missing lines. The loop and its two pointers are given.

Problem
-------
A list reads the same both ways when its first item equals its last, its second item equals its second last,
and so on. Return the smallest number of items of `nums` that must be replaced so that the list reads the same
both ways. One replacement puts any value you like at one position. The function only counts: it does not
change `nums`.

Examples
--------
    changes_needed([7, 3, 9, 3, 7])   ->  0
    changes_needed([1, 2, 3, 4])      ->  2     (for example to [1, 2, 2, 1])
    changes_needed([5, 8, 6, 2, 5])   ->  1     (8 and 2 differ; the middle 6 has no partner)
    changes_needed([4, 9])            ->  1
    changes_needed([4])               ->  0
    changes_needed([])                ->  0

Aim for
-------
O(n) time and O(1) extra space: two pointers, and no reversed copy of the list.
"""

from __future__ import annotations


def changes_needed(nums: list[int]) -> int:
    lo, hi = 0, len(nums) - 1  # one pointer at each end
    changes = 0
    while lo < hi:  # a pair needs two different positions
        # 1. look at the two ends: if the two values differ, count one replacement.
        # TODO: your code here
        raise NotImplementedError
        # 2. move what is finished. Each position has one partner only, its mirror image.
        # TODO: your code here
        raise NotImplementedError
    return changes
