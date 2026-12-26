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

# >>> HIDE
HINTS = [
    "Pick any mid. The rotation point is either left of mid or right of it, so at least one of "
    "nums[lo..mid] and nums[mid..hi] is sorted. How do you tell which?",
    "nums[lo] <= nums[mid] means the left half nums[lo..mid] is sorted (no rotation point inside). "
    "Otherwise the right half nums[mid..hi] is sorted.",
    "If the left half is sorted and nums[lo] <= target < nums[mid], search left (hi = mid - 1), else "
    "search right (lo = mid + 1). Mirror image when the right half is sorted: "
    "nums[mid] < target <= nums[hi] -> lo = mid + 1, else hi = mid - 1.",
]
# <<< HIDE


def search_rotated(nums: list[int], target: int) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(nums) - 1  # invariant: if target is present, it is in nums[lo..hi]
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            # Left half nums[lo..mid] is sorted. `<=` matters when lo == mid (range of 1-2 items).
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            # Right half nums[mid..hi] is sorted.
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time, O(1) space.
# Why it works: every step discards a half that provably cannot contain target - either it is the
#   sorted half and target is outside its [min, max] range, or it is the other half and target IS
#   inside the sorted half's range.
# Two-pass alternative (often easier to get right): find the index of the minimum with alg28, then
#   run a normal binary search on nums[:k] or nums[k:] (compare target with nums[-1] to choose).
# Common bugs:
#   * nums[lo] < nums[mid] instead of <=: with two elements, e.g. [3, 1] searching 1, lo == mid and
#     the strict test picks the wrong half.
#   * Using strict/non-strict comparisons inconsistently in the range tests (target equal to
#     nums[lo] or nums[hi] must stay in the range that contains it).
# Follow-ups interviewers ask:
#   * Duplicates allowed (LeetCode 81)?  When nums[lo] == nums[mid] == nums[hi] you cannot tell which
#     half is sorted: shrink with lo += 1, hi -= 1. Worst case becomes O(n) (e.g. [1,1,1,1,0,1,1]).
#   * Return the rotation amount?  It is the index of the minimum (alg28).
# Related: alg25 (plain search), alg28 (rotation point).
# <<< HIDE
