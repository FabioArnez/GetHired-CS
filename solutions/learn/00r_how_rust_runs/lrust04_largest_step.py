"""lrust04 · Largest Step Between Neighbours  (easy · 10 min)

Lesson: Option, match and numbers (learn/00r_how_rust_runs)
Kind: write it yourself.

Problem
-------
A step is the distance between two neighbours in the list, always counted as 0 or more. Return the largest step of the
list `nums`, or `None` if it has fewer than two values.

Examples
--------
    largest_step([4, 1, 9, 7])   ->  8     (from 1 to 9)
    largest_step([5, 5])         ->  0
    largest_step([5])            ->  None
    largest_step([])             ->  None

Constraints
-----------
0 <= len(nums) <= 10^5, |nums[i]| <= 10^9.

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "`nums.windows(2)` gives every pair of neighbours as a slice of two. It gives nothing when the list is too short.",
    "The step of a pair is `(w[0] - w[1]).abs()`.",
    "`max()` of an iterator is already an Option, and it is None when there was nothing to compare.",
]
# <<< HIDE


def largest_step(nums: list[int]) -> int | None:
    # >>> SOLUTION
    return max((abs(a - b) for a, b in zip(nums, nums[1:])), default=None)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. nums[1:] copies the list; itertools.pairwise(nums) does not.
# <<< HIDE
