"""lrust03 · Last Even Number  (easy · 6 min)

Lesson: Option, match and numbers (learn/00r_how_rust_runs)
Kind: complete the missing lines.

Problem
-------
Return the last even number of the list `nums`, or `None` if it has none.

Examples
--------
    last_even([4, 7, 2, 9])   ->  2
    last_even([1, 3])         ->  None
    last_even([])             ->  None

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Go through the slice from the back and stop at the first even number.",
    "When you find it, return `Some(x)`. When the loop ends without one, the answer is `None`.",
]
# <<< HIDE


def last_even(nums: list[int]) -> int | None:
    for x in reversed(nums):
        # >>> SOLUTION
        if x % 2 == 0:
            return x
        # <<< SOLUTION
    return None


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space. next((x for x in reversed(nums) if x % 2 == 0), None) is the one-line form.
# <<< HIDE
