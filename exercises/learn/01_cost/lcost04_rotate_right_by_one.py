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


def rotate_right_one(nums: list[int]) -> None:
    # TODO: your code here
    raise NotImplementedError
