"""lcpp04 · Count the Drops  (easy · 8 min)

Lesson: Pointers, numbers and undefined behaviour (learn/00c_how_cpp_runs)
Kind: write it yourself.

Problem
-------
A drop is a place where a value is followed by a smaller one. Return how many drops the list `nums` has.

Examples
--------
    count_drops([5, 3, 4, 1])   ->  2     (5 to 3, and 4 to 1)
    count_drops([1, 2, 2])      ->  0     (equal values are no drop)
    count_drops([])             ->  0

Constraints
-----------
0 <= len(nums) <= 10^5. The list may be empty.

Aim for
-------
O(n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Compare each value with the one after it. Which is the last position that has a neighbour?",
    "The condition `i < nums.size() - 1` fails for an empty vector. Move the 1 to the other side.",
    "`for (size_t i = 0; i + 1 < nums.size(); ++i)`, and in the body compare nums[i] with nums[i + 1].",
]
# <<< HIDE


def count_drops(nums: list[int]) -> int:
    # >>> SOLUTION
    drops = 0
    for i in range(len(nums) - 1):
        if nums[i] > nums[i + 1]:
            drops += 1
    return drops
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) space. range(-1) is empty, so the empty list needs no special case in Python.
# <<< HIDE
