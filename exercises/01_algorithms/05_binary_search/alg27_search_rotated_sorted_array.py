"""alg27 · Search in a Rotated Sorted Array  (medium · 25 min)

Pattern: binary search where one half is always sorted              Similar: LeetCode 33
Why it matters: tests whether you understand WHY binary search works (you can always discard half)
rather than the sorted-array recipe. The move - "at least one side of mid is well-behaved; decide
using that side" - is the kind of case analysis interviewers want to hear before you code.

Problem
-------
`nums` holds distinct integers that were sorted in increasing order and then rotated: some prefix
was moved to the end, e.g. [0, 1, 2, 4, 5, 6, 7] -> [4, 5, 6, 7, 0, 1, 2]. The rotation amount is
unknown and may be 0 (still sorted). Return the index of `target` in `nums`, or -1 if absent.

Examples
--------
    search_rotated([4, 5, 6, 7, 0, 1, 2], 0)  ->  4
    search_rotated([4, 5, 6, 7, 0, 1, 2], 3)  ->  -1
    search_rotated([6, 1, 3], 6)              ->  0
    search_rotated([1], 0)                    ->  -1
    search_rotated([], 5)                     ->  -1

Constraints
-----------
0 <= len(nums) <= 10^6, all values distinct.

Aim for
-------
O(log n) time in one binary search (two searches - find the rotation point, then search one
side - is also fine), O(1) extra space.
"""

from __future__ import annotations


def search_rotated(nums: list[int], target: int) -> int:
    # TODO: your code here
    raise NotImplementedError
