"""alg25 · Binary Search  (easy · 10 min)

Pattern: binary search on a sorted array, closed interval [lo, hi]   Similar: LeetCode 704
Why it matters: everyone "knows" binary search and many people still write an infinite loop or
an off-by-one under pressure. Write it once with an explicit loop invariant and you can reuse the
reasoning for every problem in this folder (and for bisection on thresholds, learning rates,
batch sizes...).

Problem
-------
`nums` is sorted in strictly increasing order (no duplicates). Return the index of `target` in
`nums`, or -1 if it is absent. Write the search yourself: {{do not use the `bisect` module,
`list.index` or the `in` operator :: do not use
`lower_bound`, `binary_search` or `find` :: do not use
`binary_search`, `partition_point` or `position`}}.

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

# >>> HIDE
HINTS = [
    "Compare target with the middle element. Whatever the answer, half of the remaining range cannot "
    "contain target.",
    "Keep lo, hi so that target, if present, is in nums[lo..hi] (inclusive). Loop while lo <= hi, i.e. "
    "while that range is non-empty.",
    "mid = {{(lo + hi) // 2 :: lo + (hi - lo) / 2, because lo + hi could overflow}}. Equal: return "
    "mid. nums[mid] < target: lo = mid + 1. Otherwise: hi = mid - 1. Both updates exclude mid, so "
    "the range always shrinks and the loop ends. Return -1 after the loop.{{ ::  ::  With usize, hi "
    "= mid - 1 panics when mid is 0: use a half-open range lo..hi (hi starts at len, while lo < hi, "
    "hi = mid), or i64.}}",
]
# <<< HIDE


def search(nums: list[int], target: int) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(nums) - 1  # invariant: if target is present, its index is in [lo, hi]
    while lo <= hi:  # the closed range [lo, hi] is non-empty
        mid = (lo + hi) // 2  # in Python ints do not overflow; in C/Java write lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1  # target is right of mid (mid itself is excluded: it is not target)
        else:
            hi = mid - 1  # target is left of mid
    return -1  # the range is empty: target is not there
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time (the range halves each step: about 20 steps for 10^6), O(1) space.
# The two standard templates - pick one and always use it:
#   * Closed [lo, hi], `while lo <= hi`, updates lo = mid + 1 / hi = mid - 1  (this file): best when you
#     look for an exact match and can return early.
#   * Half-open [lo, hi), `while lo < hi`, updates lo = mid + 1 / hi = mid: finds the FIRST index where
#     a condition becomes true (lower bound). See alg26, alg28, alg29.
# Common bugs:
#   * `while lo < hi` with hi = len - 1: misses the last candidate (search([7], 7) returns -1).
#   * `lo = mid` or `hi = mid` in the closed template: infinite loop when lo + 1 == hi.
#   * (lo + hi) / 2 in Python 3 is a float: use //.
#   * Overflow of lo + hi in fixed-width languages (the famous Java bug): write lo + (hi - lo) // 2.
# Follow-ups interviewers ask:
#   * Where would target be inserted?  Return lo after the loop: it is the insertion point
#     (the same value bisect.bisect_left returns).
#   * Duplicates: first/last occurrence?  alg26.
#   * Unknown length (a stream or an API with get(i))?  Exponential search: double hi until
#     nums[hi] >= target, then binary search in [hi/2, hi].
# Next: alg26 (lower/upper bound), alg27, alg28 (rotated arrays), alg29 (search on the answer).
# <<< HIDE
