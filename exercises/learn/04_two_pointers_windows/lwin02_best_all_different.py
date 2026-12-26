"""lwin02 · Largest Sum of k Different Values in a Row  (easy · 15 min)

Lesson: A window of fixed size: update, do not recompute (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
Look at every stretch of `k` consecutive values of `nums` (`k >= 1`). A stretch counts only if its `k` values
are all different. Return the largest sum of a stretch that counts, or `None` if no stretch counts.

When `k` is larger than the list there is no stretch of `k` values at all, so the answer is `None` as well.

Examples
--------
    best_all_different([1, 5, 4, 2, 9, 9, 9], 3)   ->  15     (4 + 2 + 9; a stretch with two 9s does not count)
    best_all_different([1, 2, 1, 2], 2)            ->  3
    best_all_different([4, 4, 4], 2)               ->  None   (every stretch of two holds a repeat)
    best_all_different([-5, -1, -1, -7], 2)        ->  -6     (-5 + -1; values may be negative)
    best_all_different([7], 1)                     ->  7
    best_all_different([8, 3], 3)                  ->  None   (k is larger than the list)

Constraints
-----------
0 <= len(nums) <= 10^5, 1 <= k <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n) time and O(k) extra space. Keep two things about the window, its sum and a dict of counts, and update
both when a value enters and when a value leaves.

Similar: LeetCode 2461
"""

from __future__ import annotations


def best_all_different(nums: list[int], k: int) -> int | None:
    # TODO: your code here
    raise NotImplementedError
