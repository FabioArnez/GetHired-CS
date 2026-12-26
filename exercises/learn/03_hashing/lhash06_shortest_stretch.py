"""lhash06 · Shortest Stretch That Adds Up to a Target  (medium · 20 min)

Lesson: Running totals and a memory (learn/03_hashing)
Kind: write it yourself.

Problem
-------
A stretch of a list is a run of neighbouring values: a slice `nums[i:j]` with `i < j`, so it holds at least
one value. Return the length of the shortest stretch whose values add up to exactly `target`, or `None` if
no stretch does.

The values and the target may be negative or zero.

Examples
--------
    shortest_stretch([1, 1, 1, 2, 1], 3)   ->  2      ([1, 2]; the stretch [1, 1, 1] is longer)
    shortest_stretch([3, 1, 2], 3)         ->  1      ([3] alone; [1, 2] also works but is longer)
    shortest_stretch([5, -2, 4], 7)        ->  3      (the whole list)
    shortest_stretch([4, 0, 6], 0)         ->  1      (the single 0)
    shortest_stretch([2, -2, 3], 0)        ->  2      ([2, -2])
    shortest_stretch([1, 2], 0)            ->  None   (the empty stretch does not count)
    shortest_stretch([1, 2, 3], 7)         ->  None

Constraints
-----------
0 <= len(nums) <= 10^5. Values and target are integers.

Aim for
-------
O(n) time, O(n) extra space, one pass.
"""

from __future__ import annotations


def shortest_stretch(nums: list[int], target: int) -> int | None:
    # TODO: your code here
    raise NotImplementedError
