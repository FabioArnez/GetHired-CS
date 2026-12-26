"""alg25 · Binary Search  (easy · 10 min)

Pattern: binary search on a sorted array, closed interval [lo, hi]   Similar: LeetCode 704
Why it matters: everyone "knows" binary search and many people still write an infinite loop or
an off-by-one under pressure. Write it once with an explicit loop invariant and you can reuse the
reasoning for every problem in this folder (and for bisection on thresholds, learning rates,
batch sizes...).

Problem
-------
`nums` is sorted in strictly increasing order (no duplicates). Return the index of `target` in
`nums`, or -1 if it is absent. Write the search yourself: do not use the `bisect` module,
`list.index` or the `in` operator.

Examples
--------
    search([-1, 0, 3, 5, 9, 12], 9)  ->  4
    search([-1, 0, 3, 5, 9, 12], 2)  ->  -1
    search([], 7)                    ->  -1
    search([7], 7)                   ->  0

Constraints
-----------
0 <= len(nums) <= 10^6, all values distinct.

Aim for
-------
O(log n) time, O(1) extra space. State the invariant: "if target is in nums, it is in nums[lo..hi]".
"""

from __future__ import annotations


def search(nums: list[int], target: int) -> int:
    # TODO: your code here
    raise NotImplementedError
