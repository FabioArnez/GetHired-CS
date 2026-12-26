"""alg07 · Longest Consecutive Sequence  (medium · 25 min)

Pattern: hash set + "only start counting at the start of a run"        Similar: LeetCode 128
Why it matters: the obvious answer is to sort (O(n log n)). Getting O(n) needs one small but
deep observation, and then an amortized-complexity argument ("the inner loop is nested but the
total work is still O(n)"), which is exactly the kind of reasoning interviewers probe.

Problem
-------
Given an unsorted list of integers `nums`, return the length of the longest run of consecutive
integers v, v+1, ..., v+L-1 that all appear in nums (at any positions). Duplicates count once.
An empty list gives 0.

Examples
--------
    longest_consecutive([9, 1, -1, 8, 0, 7, 3])   ->  3      (7, 8, 9  and  -1, 0, 1)
    longest_consecutive([5, 5, 6, 6, 7])          ->  3      (duplicates count once)
    longest_consecutive([10, 30, 20])             ->  1
    longest_consecutive([])                       ->  0

Constraints
-----------
0 <= len(nums) <= 10^5, -10^9 <= nums[i] <= 10^9.

Aim for
-------
O(n) time and O(n) space. Explain why the total number of inner-loop steps is at most n.
"""

from __future__ import annotations


def longest_consecutive(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
