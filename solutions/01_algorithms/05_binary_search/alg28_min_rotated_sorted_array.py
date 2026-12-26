"""alg28 · Minimum of a Rotated Sorted Array  (medium · 20 min)

Pattern: "first True" binary search against the last element        Similar: LeetCode 153
Why it matters: finding a rotation point or a change point with O(log n) probes. The problem is
short, so the interviewer listens for the reasoning: which comparison splits the array into a
False...False True...True pattern? (Answer: nums[i] <= nums[-1].)

Problem
-------
`nums` holds distinct integers that were sorted in increasing order and then rotated by an
unknown amount (possibly 0), e.g. [1, 2, 3, 4, 5] -> [3, 4, 5, 1, 2]. Return the minimum value.

Examples
--------
    find_min([3, 4, 5, 1, 2])        ->  1
    find_min([4, 5, 6, 7, 0, 1, 2])  ->  0
    find_min([11, 13, 15, 17])       ->  11     not rotated
    find_min([2, 1])                 ->  1

Constraints
-----------
1 <= len(nums) <= 10^6, all values distinct.

Aim for
-------
O(log n) time, O(1) extra space. min(nums) is the O(n) baseline to mention, not the answer.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Elements before the minimum are all larger than the last element; the minimum and everything after "
    "it are <= the last element.",
    "So the condition nums[i] <= {{nums[-1] :: nums.back() :: nums[n - 1]}} is False...False "
    "True...True, and the minimum is the first True. That is the 'first True' binary search.",
    "lo, hi = 0, len(nums) - 1; while lo < hi: mid = {{(lo + hi) // 2 :: lo + (hi - lo) / 2}}; if "
    "nums[mid] > nums[hi]: lo = mid + 1 (the minimum is right of mid) else: hi = mid (mid may be the "
    "minimum). Return nums[lo].",
]
# <<< HIDE


def find_min(nums: list[int]) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(nums) - 1  # invariant: the minimum's index is in [lo, hi]
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1  # a drop happens somewhere after mid: the minimum is strictly right of mid
        else:
            hi = mid  # nums[mid..hi] is sorted, so the minimum is at mid or to its left
    return nums[lo]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time, O(1) space.
# Why compare with nums[hi] and not nums[lo]: in an unrotated array nums[mid] > nums[lo] holds, and a
#   "min is right of mid" rule based on nums[lo] would walk away from the true minimum at index 0.
#   Comparing with the right end works for every rotation, including 0.
# Why `while lo < hi` and hi = mid (not mid - 1): mid itself can be the answer; the loop stops when one
#   candidate is left, so there is no "not found" case.
# Common bugs:
#   * Mixing the templates (while lo <= hi with hi = mid): infinite loop.
#   * Returning the index when the value was asked (or vice versa). The index is the rotation amount.
# Follow-ups interviewers ask:
#   * Duplicates allowed (LeetCode 154)?  When nums[mid] == nums[hi] you cannot decide: hi -= 1.
#     Still correct, but worst case O(n) (e.g. [1, 1, 1, 0, 1]) - and no algorithm can do better.
#   * How many times was it rotated?  The index of the minimum.
#   * Peak element in an unsorted array (LeetCode 162)?  Same template with nums[mid] < nums[mid + 1].
# Related: alg27 (search in the rotated array), alg26 (the same template on a simpler condition).
# <<< HIDE
