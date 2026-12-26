"""lrec03 · Count the Runs, by Halves  (easy · 10 min)

Lesson: Recursion that branches: the tree of calls and its cost (learn/08_recursion)
Kind: complete the missing lines. The base case and the middle are given.

Problem
-------
A run is a stretch of equal values that cannot be made longer: [7, 7, 2, 2, 2, 7] has three runs (7 7, then
2 2 2, then 7). Return the number of runs among `nums[lo]` to `nums[hi]`, both ends included.

Write it as a recursion on halves: count the runs of the left half and of the right half, then join the two
answers. Joining takes one look at the two values next to the cut.

Examples
--------
    count_runs([7, 7, 2, 2, 2, 7], 0, 5)  ->  3
    count_runs([7, 7, 2, 2, 2, 7], 1, 3)  ->  2     (7, then 2 2)
    count_runs([4, 4, 4, 4], 0, 3)        ->  1
    count_runs([1, 2, 3], 0, 2)           ->  3
    count_runs([5], 0, 0)                 ->  1

Constraints
-----------
1 <= len(nums) <= 10^5, 0 <= lo <= hi < len(nums).

Aim for
-------
2n - 1 calls for a range of n values and a call stack about log2(n) deep. Pass positions, not slices.
"""

from __future__ import annotations


def count_runs(nums: list[int], lo: int, hi: int) -> int:
    if lo == hi:  # 1. base case: one value is one run
        return 1
    mid = (lo + hi) // 2
    # 2. smaller calls: the runs of the left half and the runs of the right half.
    # TODO: your code here
    raise NotImplementedError
    # 3. one step: join the two answers into the answer for lo to hi.
    # TODO: your code here
    raise NotImplementedError
