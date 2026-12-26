"""lbs02 · Closest Value in a Sorted List  (easy · 15 min)

Lesson: Find the boundary: the first position where a test turns true (learn/06_binary_search)
Kind: write it yourself.

Problem
-------
`nums` is a list of integers sorted from small to large. It is not empty, and values may repeat. Return the
value of `nums` that is closest to `x`. If two values are equally close, return the smaller one.

Write the search loop yourself. The list can be long, so do not walk along it: look at about log2(n) of its
values.

Examples
--------
    closest_value([1, 4, 9, 15], 10)   ->  9
    closest_value([1, 4, 9, 15], 4)    ->  4      (x itself is in the list)
    closest_value([1, 4, 9, 15], 12)   ->  9      (9 and 15 are both 3 away: the smaller one)
    closest_value([1, 4, 9, 15], -7)   ->  1      (x is smaller than every value)
    closest_value([1, 4, 9, 15], 99)   ->  15     (x is larger than every value)
    closest_value([5], 5)              ->  5

Constraints
-----------
1 <= len(nums) <= 10^6. Values and `x` are integers and may be negative.

Aim for
-------
O(log n) time, O(1) extra space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The closest value is next to the place where the values stop being smaller than x. Which test finds that "
    "place?",
    "Find the first position whose value is at least x: the test is `nums[mid] >= x`, the range starts as "
    "`lo, hi = 0, len(nums)`. Everything to the left of the result is smaller than x.",
    "Only two values can be the answer: the one at the boundary (the smallest value that is at least x) and the "
    "one right before it (the largest value below x). Either of them can be missing: the boundary can be 0 or "
    "len(nums).",
    "If lo == 0 return nums[0]. If lo == len(nums) return nums[-1]. Otherwise compare the distances "
    "`x - nums[lo - 1]` and `nums[lo] - x`, and let the smaller value win a tie with `<=`.",
]
# <<< HIDE


def closest_value(nums: list[int], x: int) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(nums)  # the first position whose value is at least x; len(nums) means "there is none"
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] >= x:
            hi = mid  # mid passes: it could be the first such position
        else:
            lo = mid + 1  # mid is smaller than x, and so is everything to its left
    # Everything to the left of lo is smaller than x, everything from lo on is at least x.
    # So the closest value is one of the two neighbours of the boundary.
    if lo == 0:
        return nums[0]  # no value is smaller than x
    if lo == len(nums):
        return nums[-1]  # no value is at least x
    below, above = nums[lo - 1], nums[lo]
    return below if x - below <= above - x else above  # `<=`: a tie goes to the smaller value
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) time for the loop, then two reads: O(1) extra space.
# The twist: the loop does not find the answer, it finds the place where the answer must be. A boundary splits
#   the list into "smaller than x" and "at least x", and the closest value is the last of the first part or the
#   first of the second.
# The two ends are the cases the lesson warned about:
#   * lo == len(nums): no position passes. `nums[lo]` would raise IndexError.
#   * lo == 0: there is no position before the boundary. `nums[lo - 1]` would not raise: it is `nums[-1]`, the
#     LAST item, and the function would quietly compare x with the wrong value.
# Why `<=` in the last line: with x = 12 between 9 and 15 both distances are 3, and the smaller value must win.
# With the library the loop is one call: `lo = bisect.bisect_left(nums, x)`. The rest stays the same.
# The slow way, `min(nums, key=lambda v: (abs(v - x), v))`, is right and reads every value: O(n).
# <<< HIDE
