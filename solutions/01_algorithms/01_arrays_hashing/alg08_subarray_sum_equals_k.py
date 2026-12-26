"""alg08 · Subarray Sum Equals K  (medium · 25 min)

Pattern: prefix sums + hash map of prefix counts        Similar: LeetCode 560
Why it matters: "sum of a range = difference of two prefix sums" turns a two-index search into
a one-pass lookup, the same move as Two Sum (alg01). Negative numbers are the twist: they break
the sliding-window instinct, and interviewers check whether you notice.

Problem
-------
Given a list of integers `nums` (negatives and zeros allowed) and an integer k, return the
number of contiguous, non-empty slices nums[i:j] (0 <= i < j <= len(nums)) whose sum is k.
Slices at different positions count separately even if their values are equal.

Examples
--------
    subarray_sum([1, 2, 3, -2, 2], 3)   ->  4      ([1, 2], [2, 3, -2], [3], [3, -2, 2])
    subarray_sum([2, -2, 2], 2)         ->  3      ([2] twice, and [2, -2, 2])
    subarray_sum([0, 0, 0], 0)          ->  6      (every slice)
    subarray_sum([1, 2], 7)             ->  0

Constraints
-----------
1 <= len(nums) <= 2 * 10^4, -1000 <= nums[i] <= 1000, -10^7 <= k <= 10^7.

Aim for
-------
O(n) time and O(n) space, one pass. Say why a sliding window does not work here.
"""

from __future__ import annotations

# >>> HIDE
from collections import defaultdict

HINTS = [
    "Let P[j] = nums[0] + ... + nums[j-1] (P[0] = 0). Then sum(nums[i:j]) = P[j] - P[i].",
    "So for each end j you need the number of earlier i with P[i] = P[j] - k. That is a lookup, like Two Sum.",
    "Keep a {{dict :: unordered_map :: HashMap}} counting how many times each prefix sum has "
    "occurred, starting with the count 1 for the sum 0 (the empty prefix). For each x: total += x; "
    "answer += seen[total - k]; then seen[total] += 1.",
]
# <<< HIDE


def subarray_sum(nums: list[int], k: int) -> int:
    # >>> SOLUTION
    seen: defaultdict[int, int] = defaultdict(int)
    seen[0] = 1  # the empty prefix: lets slices that start at index 0 be counted
    total = 0  # prefix sum of nums[0 .. j]
    count = 0
    for x in nums:
        total += x
        count += seen[total - k]  # earlier prefixes P[i] with total - P[i] == k
        seen[total] += 1  # record AFTER the lookup, so we never count an empty slice
    return count
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space for the prefix-count map.
# Why not a sliding window? A window works when extending it can only increase the sum
#   (all values positive): then "sum too big -> shrink from the left" is safe. With negatives
#   or zeros, extending can lower the sum, so no monotone rule tells you which end to move.
# The {0: 1} initialization counts slices that start at index 0 (P[i] = P[0] = 0). Forgetting
#   it is the most common bug; the example [3] with k = 3 exposes it.
# Order inside the loop: look up BEFORE inserting the current prefix; otherwise with k = 0
#   every position would match itself (an empty slice).
# Brute force for the discussion: O(n^2) with a running sum per start index; O(n^3) if you
#   re-sum each slice. Mention both, code the O(n) one.
# Follow-ups:
#   * Longest slice with sum k: store the FIRST index of each prefix sum instead of a count.
#   * Count slices with sum divisible by m (LeetCode 974): key = prefix % m (Python's % is
#     already non-negative for positive m).
#   * All values positive: sliding window, O(1) space (03_sliding_window).
#   * Number of submatrices summing to k: fix a pair of rows, collapse to 1-D, reuse this.
# Related: alg01 (complement lookup), py04 (prefix sums), 03_sliding_window.
# <<< HIDE
