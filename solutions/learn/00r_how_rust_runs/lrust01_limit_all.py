"""lrust01 · Limit Every Value  (easy · 6 min)

Lesson: Ownership and borrowing (learn/00r_how_rust_runs)
Kind: complete the missing lines.

Problem
-------
`limit_each(nums, top)` changes the list `nums` in place: every value above `top` becomes `top`. The other values stay as
they are. It returns nothing.

Examples
--------
    nums = [3, 9, 5, 12];  limit_each(nums, 6)   ->  nums is now [3, 6, 5, 6]
    nums = [];             limit_each(nums, 6)   ->  nums is still []

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "`nums.iter_mut()` lends the elements one after the other, each as a `&mut i32`.",
    "If x is a reference to an element, `*x` is the element. Compare and assign with the star.",
    "`for x in nums.iter_mut() { if *x > top { *x = top; } }`",
]
# <<< HIDE


def limit_each(nums: list[int], top: int) -> None:
    for i, x in enumerate(nums):
        # >>> SOLUTION
        if x > top:
            nums[i] = top
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space.
# Assigning to x would only give the name x another object: the list changes when you assign to nums[i].
# <<< HIDE
