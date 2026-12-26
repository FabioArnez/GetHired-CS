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

# >>> HIDE
HINTS = [
    "Part 3: the items at positions i and j change places. Python can swap two places of a list in one line, "
    "with no helper variable.",
    "The swap is `nums[i], nums[j] = nums[j], nums[i]`.",
    "Part 4: after the swap, `i` moves one place to the right and `j` one place to the left: `i += 1` and "
    "`j -= 1`. Without these two lines the loop never ends.",
]
# <<< HIDE


def reverse_in_place(nums: list[int]) -> None:
    i = 0  # 1. one index at each end of the list
    j = len(nums) - 1
    while i < j:  # 2. until the two indices meet
        # 3. swap the items at i and j. No new list: two items change places.
        # >>> SOLUTION
        nums[i], nums[j] = nums[j], nums[i]
        # <<< SOLUTION
        # 4. move both indices one place towards the middle.
        # >>> SOLUTION
        i += 1
        j -= 1
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (n // 2 swaps), O(1) extra space (the two indices).
# The loop stops when the indices meet, so the middle item of a list of odd length is never touched, and lists
#   of length 0 and 1 never enter the loop.
# `nums[i], nums[j] = nums[j], nums[i]` reads both values before it writes either, which is why no helper
#   variable is needed. In most other languages you write `tmp = a; a = b; b = tmp`.
# What this is not: `nums[::-1]` builds a new list (O(n) extra space) and leaves `nums` alone.
#   `nums[:] = nums[::-1]` changes the same list but builds the copy first, so it is O(n) extra space as well.
#   `nums.reverse()` is the built-in that does what you wrote here.
# Follow-up: reverse only the part between two positions. It is the same loop with other start values for
#   i and j, and it is the building block for rotating a list by k places in place (see the Notes of lcost04).
# <<< HIDE
