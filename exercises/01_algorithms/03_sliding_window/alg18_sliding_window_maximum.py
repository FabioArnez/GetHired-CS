"""alg18 · Sliding Window Maximum  (hard · 30 min)

Pattern: monotonic deque (indices, values decreasing front to back)         Similar: LeetCode 239
Why it matters: the monotonic deque is the one data structure in this folder you cannot improvise
under pressure. It is 1-D max-pooling with stride 1 done in O(n), and the same trick powers
streaming max/min statistics (e.g. a running peak detector on a sensor or a reward signal).

Problem
-------
Given a list `nums` and a window size `k`, slide a window of length k from the left end to the
right end, one position at a time. Return the list of window maxima: element i of the result is
max(nums[i : i + k]), for i = 0 .. len(nums) - k.

Examples
--------
    max_sliding_window([1, 3, -1, -3, 5, 3, 6, 7], 3)  ->  [3, 3, 5, 5, 6, 7]
    max_sliding_window([9, 8, 7, 6], 2)                ->  [9, 8, 7]
    max_sliding_window([4], 1)                         ->  [4]

Constraints
-----------
1 <= k <= len(nums) <= 10^5, values are arbitrary ints (negative and repeated values allowed).

Aim for
-------
O(n) time, O(k) extra space. The O(n k) "max of every slice" answer is the baseline to state first.
"""

from __future__ import annotations


def max_sliding_window(nums: list[int], k: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
