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

# >>> HIDE
HINTS = [
    "Step 1: the two ends are mirror images of each other. They need a replacement only when their values "
    "differ, and then replacing one of the two is enough.",
    "Step 1 is `if nums[lo] != nums[hi]: changes += 1`. Do not return here: the count goes on to the next pair.",
    "Step 2: each position has only one partner, and it has now met it. So both are finished and both "
    "pointers move: `lo += 1` and `hi -= 1`. Without these two lines the loop never ends.",
]
# <<< HIDE


def changes_needed(nums: list[int]) -> int:
    lo, hi = 0, len(nums) - 1  # one pointer at each end
    changes = 0
    while lo < hi:  # a pair needs two different positions
        # 1. look at the two ends: if the two values differ, count one replacement.
        # >>> SOLUTION
        if nums[lo] != nums[hi]:
            changes += 1
        # <<< SOLUTION
        # 2. move what is finished. Each position has one partner only, its mirror image.
        # >>> SOLUTION
        lo += 1
        hi -= 1
        # <<< SOLUTION
    return changes


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (n // 2 rounds), O(1) extra space.
# The twist against reads_same: a difference is counted and the walk goes on, where reads_same returns False.
# Why the count is the smallest possible: the mirror pairs do not share positions, so they are independent.
#   A pair of different values needs at least one replacement, and one is enough (copy one value onto the other).
# `lo < hi` leaves the middle item of an odd-length list alone: it is its own mirror image and never needs a change.
# The one-liner `sum(a != b for a, b in zip(nums, reversed(nums))) // 2` gives the same number, but it compares
#   every pair twice. `reversed` does not copy, so it is still O(1) extra space; `nums[::-1]` would be O(n).
# <<< HIDE
