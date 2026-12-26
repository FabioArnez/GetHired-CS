"""alg05 · Top K Frequent Elements  (medium · 20 min)

Pattern: counting + bucket sort by frequency (or a size-k heap)        Similar: LeetCode 347
Why it matters: "top k by some score" is everywhere (most common tokens, most confident
predictions, heavy hitters in logs). The interview hinge is beating O(n log n): a heap gives
O(n log k), and the observation "a frequency is at most n" gives O(n) with buckets.

Problem
-------
Given a list of integers `nums` and an integer k, return the k values that occur most often.

Ties: the input guarantees the answer is unique, i.e. the k-th most frequent value occurs
strictly more often than every value outside the answer. Values inside the answer may share a
count. Return the k values in any order.

Examples
--------
    top_k_frequent([4, 4, 4, 6, 6, 9], 2)       ->  [4, 6]
    top_k_frequent([7], 1)                      ->  [7]
    top_k_frequent([5, -1, 5, -1, 2, 5], 1)     ->  [5]
    top_k_frequent([1, 1, 2, 2, 3], 2)          ->  [1, 2]      (a tie inside the answer is fine)

Constraints
-----------
1 <= len(nums) <= 10^5, 1 <= k <= number of distinct values, answer unique as described.

Aim for
-------
O(n) time with bucket sort. Explain the O(n log k) heap alternative and when you would prefer it.
"""

from __future__ import annotations


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
