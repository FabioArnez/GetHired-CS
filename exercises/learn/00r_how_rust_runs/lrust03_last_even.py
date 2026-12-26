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


def last_even(nums: list[int]) -> int | None:
    for x in reversed(nums):
        # TODO: your code here
        raise NotImplementedError
    return None
