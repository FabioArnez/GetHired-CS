"""alg26 · First and Last Position of a Target  (medium · 20 min)

Pattern: lower bound / upper bound ("first index where a condition is true")   Similar: LeetCode 34
Why it matters: this is the binary search you actually use - bisect_left / bisect_right, counting
occurrences, range queries on sorted data, finding the first checkpoint or threshold where a
metric crosses a value. The half-open template here is the one to memorise.

Problem
-------
`nums` is sorted in non-decreasing order (duplicates allowed). Return `[first, last]`, the
smallest and largest indices i with nums[i] == target, or `[-1, -1]` if target does not occur.
Write the searches yourself ({{no `bisect`, no `list.index` :: no `lower_bound`, no `equal_range` :: no `binary_search`, no `partition_point`}}).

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

# >>> HIDE
HINTS = [
    "Finding some index of target is easy; walking outwards from it is O(n) when every element equals "
    "target. Instead search directly for the boundaries.",
    "first = the smallest i with nums[i] >= target. last + 1 = the smallest i with nums[i] > target. Both "
    "are 'first index where a monotone condition becomes True'.",
    "Write one helper: lo, hi = 0, len(nums); while lo < hi: mid = {{(lo + hi) // 2 :: lo + (hi - "
    "lo) / 2}}; if cond(nums[mid]): hi = mid else: lo = mid + 1; return lo. Then check that "
    "nums[first] == target before answering.",
]
# <<< HIDE


def search_range(nums: list[int], target: int) -> list[int]:
    # >>> SOLUTION
    def first_true(cond) -> int:
        """Smallest i with cond(nums[i]) True, or len(nums) if none.
        Requires cond to be False...False True...True along nums (monotone)."""
        lo, hi = 0, len(nums)  # invariant: the answer is in [lo, hi]; hi = len(nums) means "none"
        while lo < hi:
            mid = (lo + hi) // 2
            if cond(nums[mid]):
                hi = mid  # mid might be the first True: keep it
            else:
                lo = mid + 1  # mid is False, so the first True is to its right
        return lo

    first = first_true(lambda v: v >= target)
    if first == len(nums) or nums[first] != target:
        return [-1, -1]
    last = first_true(lambda v: v > target) - 1
    return [first, last]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: two binary searches, O(log n) time, O(1) space.
# The "first True" template (half-open [lo, hi), `while lo < hi`, hi = mid / lo = mid + 1):
#   * It always terminates: mid < hi, so both updates shrink the range.
#   * It returns len(nums) when the condition is never true - check that before indexing.
#   * first_true(v >= x) is bisect_left(nums, x); first_true(v > x) is bisect_right(nums, x).
#     In production code, use bisect; in an interview, know how to write it.
# Common bugs:
#   * Linear expansion after finding one match (O(n) on [7] * 10^6).
#   * Mixing templates (closed-interval loop condition with hi = mid): infinite loop.
#   * Forgetting the "not found" check: first can be len(nums), or nums[first] can be > target.
# Follow-ups interviewers ask:
#   * Count occurrences?  last - first + 1, or bisect_right - bisect_left.
#   * Values within [a, b]?  bisect_left(nums, a) .. bisect_right(nums, b) - 1.
#   * Floats and a threshold (e.g. the first calibration score above a quantile)?  Same template,
#     the condition is just `v > threshold`.
# Related: alg25 (exact match), alg28 and alg29 (the same template on other conditions).
# <<< HIDE
