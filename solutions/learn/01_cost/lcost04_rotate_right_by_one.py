"""lcost04 · Rotate Right by One, In Place  (easy · 12 min)

Lesson: Space, trade-offs and what n allows (learn/01_cost)
Kind: write it yourself.

Problem
-------
Move every item of `nums` one place to the right, in place. The last item has no place to its right: it moves
to the front. After the call, the list that was passed in holds the moved items. The function returns None.

Use O(1) extra space: a few variables, and no second list. A slice counts as a second list, because a slice is
a copy.

Examples
--------
    nums = [1, 2, 3, 4]     rotate_right_one(nums)     nums is now [4, 1, 2, 3]
    nums = [5, 6]           rotate_right_one(nums)     nums is now [6, 5]
    nums = [9]              rotate_right_one(nums)     nums is still [9]
    nums = []               rotate_right_one(nums)     nums is still []

Constraints
-----------
0 <= len(nums) <= 10^5.

Aim for
-------
O(n) time and O(1) extra space. One test measures the memory that your function allocates.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Every item moves one place to the right, so one value is overwritten before it has anywhere to go. "
    "Which one? Save it in a variable first.",
    "Moving an item is `nums[i] = nums[i - 1]`. Try [1, 2, 3] on paper with i going from left to right: "
    "you get [1, 1, 1]. In which direction must i go so that you never overwrite a value you still need?",
    "Walk from the right: `for i in range(len(nums) - 1, 0, -1): nums[i] = nums[i - 1]`. Then put the saved "
    "last value at `nums[0]`.",
    "An empty list has no last item, so `nums[-1]` fails on it. Start with `if len(nums) < 2: return`.",
]
# <<< HIDE


def rotate_right_one(nums: list[int]) -> None:
    # >>> SOLUTION
    n = len(nums)
    if n < 2:
        return  # nothing moves, and an empty list has no last item to save
    last = nums[n - 1]  # the one value that would be lost: keep it in a variable (O(1) extra space)
    for i in range(n - 1, 0, -1):  # from the right, so every item is copied before it is overwritten
        nums[i] = nums[i - 1]
    nums[0] = last
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space (`n`, `last` and `i`).
# The twist: in place, the order of the writes matters. Going from the left, `nums[1] = nums[0]` destroys the
#   old nums[1] before it has been moved, and the first value smears over the whole list. Going from the right,
#   each place is read before it is written.
# A second way goes from the left and carries the displaced value along:
#   `carry = nums[-1]`, then for each i: `carry, nums[i] = nums[i], carry`.
# `nums.insert(0, nums.pop())` does the same in one line. It is still O(n) time, because `insert(0, ...)`
#   moves every item, and O(1) extra space.
# What does not count as in place: `nums[:] = nums[-1:] + nums[:-1]` changes the same list, but it builds two
#   slices and their sum first: O(n) extra space. `nums = nums[-1:] + nums[:-1]` does not even change the
#   caller's list: it gives the name `nums` to a new one.
# Follow-up: rotate by k places. Calling this function k times is O(n * k) time and O(1) space. Slicing is
#   O(n) time and O(n) space. Three reversals get both: reverse the whole list, then the first k items, then
#   the rest (lcost03 is the loop you need). O(n) time, O(1) extra space.
# <<< HIDE
