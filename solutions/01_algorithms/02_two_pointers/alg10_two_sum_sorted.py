"""alg10 · Two Sum on a Sorted Array  (medium · 15 min)

Pattern: opposite-end two pointers on sorted input        Similar: LeetCode 167
Why it matters: the canonical two-pointer problem, and the inner loop of 3Sum (alg11). The
point is not the code (six lines) but the correctness argument: why moving a pointer never
skips the answer. Interviewers often ask for that argument explicitly.

Problem
-------
Given a list of integers `nums` sorted in non-decreasing order and an integer `target`, return
the 0-based indices [i, j] with i < j such that nums[i] + nums[j] == target. Exactly one such
pair exists. Use O(1) extra space (no {{dict :: map}}, no set).

Examples
--------
    two_sum_sorted([1, 2, 4, 8, 16], 12)   ->  [2, 3]
    two_sum_sorted([-5, -2, 0, 3, 7], 1)   ->  [1, 3]
    two_sum_sorted([2, 2, 3], 4)           ->  [0, 1]

Constraints
-----------
2 <= len(nums) <= 10^5, values and target fit in 64-bit ints.

Aim for
-------
O(n) time, O(1) extra space. Be ready to explain why the two-pointer walk cannot miss the pair.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The alg01 {{dict :: hash map}} works but uses O(n) space. Sortedness is extra information: use "
    "it.",
    "Put lo at the smallest value and hi at the largest. If their sum is too small, which pointer can "
    "increase it? If too big, which can decrease it?",
    "while lo < hi: s = nums[lo] + nums[hi]; s == target -> return; s < target -> lo += 1; else hi -= 1.",
]
# <<< HIDE


def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    # >>> SOLUTION
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        s = nums[lo] + nums[hi]
        if s == target:
            return [lo, hi]
        if s < target:
            lo += 1  # nums[lo] + (anything <= nums[hi]) is too small: nums[lo] is useless
        else:
            hi -= 1  # nums[hi] + (anything >= nums[lo]) is too big: nums[hi] is useless
    raise ValueError("no pair sums to target")
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (each step moves one pointer inward; at most n - 1 steps), O(1) space.
# Correctness argument (say it): if nums[lo] + nums[hi] < target, then nums[lo] plus ANY
#   remaining partner (all <= nums[hi]) is also < target, so index lo is in no solution and
#   can be discarded. Symmetrically for > target and hi. Each move discards an index that
#   cannot be part of the answer, so the answer is never skipped.
# Alternatives: binary search for target - nums[i] for each i: O(n log n), O(1) space.
#   The alg01 hash map: O(n) time but O(n) space, and it ignores the sortedness (a hint that
#   the interviewer expected something else).
# Pitfalls: `while lo <= hi` pairs an element with itself; returning 1-based indices when the
#   problem says 0-based (LeetCode 167 is 1-based: read the statement).
# Follow-ups:
#   * Count all pairs (with duplicates): when s == target and nums[lo] != nums[hi], count the
#     runs of equal values at both ends and multiply; when they are equal, it is C(run, 2).
#   * Pair with sum closest to target: same walk, track the best |s - target|.
#   * Input is a BST (LeetCode 653): in-order iterators from both ends act as lo and hi.
#   * 3Sum / 4Sum: fix one (or two) values and run this inside (alg11).
# Related: alg01 (unsorted version), alg11 (3Sum), alg12 (container with most water).
# <<< HIDE
