"""alg08 · Subarray Sum Equals K  (medium · 25 min)

Pattern: prefix sums + hash map of prefix counts        Similar: LeetCode 560
Why it matters: "sum of a range = difference of two prefix sums" turns a two-index search into
a one-pass lookup, the same move as Two Sum (alg01). Negative numbers are the twist: they break
the sliding-window instinct, and interviewers check whether you notice.

Problem
-------
Given a list of integers `nums` (negatives and zeros allowed) and an integer k, return the
number of contiguous, non-empty slices nums[i:j] (0 <= i < j <= len(nums)) whose sum is k.
Slices at different positions count separately even if their values are equal.

Examples
--------
    subarray_sum([1, 2, 3, -2, 2], 3)   ->  4      ([1, 2], [2, 3, -2], [3], [3, -2, 2])
    subarray_sum([2, -2, 2], 2)         ->  3      ([2] twice, and [2, -2, 2])
    subarray_sum([0, 0, 0], 0)          ->  6      (every slice)
    subarray_sum([1, 2], 7)             ->  0

Constraints
-----------
1 <= len(nums) <= 2 * 10^4, -1000 <= nums[i] <= 1000, -10^7 <= k <= 10^7.

Aim for
-------
O(n) time and O(n) space, one pass. Say why a sliding window does not work here.
"""

from __future__ import annotations


def subarray_sum(nums: list[int], k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
