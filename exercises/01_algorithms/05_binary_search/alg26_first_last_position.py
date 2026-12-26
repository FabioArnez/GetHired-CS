"""alg26 · First and Last Position of a Target  (medium · 20 min)

Pattern: lower bound / upper bound ("first index where a condition is true")   Similar: LeetCode 34
Why it matters: this is the binary search you actually use - bisect_left / bisect_right, counting
occurrences, range queries on sorted data, finding the first checkpoint or threshold where a
metric crosses a value. The half-open template here is the one to memorise.

Problem
-------
`nums` is sorted in non-decreasing order (duplicates allowed). Return `[first, last]`, the
smallest and largest indices i with nums[i] == target, or `[-1, -1]` if target does not occur.
Write the searches yourself (no `bisect`, no `list.index`).

Examples
--------
    search_range([5, 7, 7, 8, 8, 10], 8)  ->  [3, 4]
    search_range([5, 7, 7, 8, 8, 10], 6)  ->  [-1, -1]
    search_range([2, 2, 2], 2)            ->  [0, 2]
    search_range([], 0)                   ->  [-1, -1]

Constraints
-----------
0 <= len(nums) <= 10^6.

Aim for
-------
O(log n) time even when target fills the whole array. "Find one occurrence, then walk left and
right" is O(n) in that case.
"""

from __future__ import annotations


def search_range(nums: list[int], target: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
