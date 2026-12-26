"""lcpp01 · Limit Every Value  (easy · 6 min)

Lesson: Copies and references (learn/00c_how_cpp_runs)
Kind: complete the missing lines.

Problem
-------
`limit_all(nums, top)` changes the list `nums` in place: every value above `top` becomes `top`. The other values stay as
they are. It returns nothing.

Examples
--------
    nums = [3, 9, 5, 12];  limit_all(nums, 6)   ->  nums is now [3, 6, 5, 6]
    nums = [];             limit_all(nums, 6)   ->  nums is still []

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "In C++ the loop variable is a copy of the element, unless its type ends in `&`.",
    "`for (int& x : nums)` gives you the elements themselves. In the body, compare x with top.",
    "The body is one line: if x is above top, set x to top. `x = min(x, top);` does the same.",
]
# <<< HIDE


def limit_all(nums: list[int], top: int) -> None:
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
