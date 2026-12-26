"""alg76 · Maximum Subarray (Kadane)  (medium · 15 min)

Pattern: running "best ending here" (Kadane: greedy reset = 1-D DP)   Similar: LeetCode 53
Why it matters: a one-loop algorithm with a real invariant behind it. Interviewers want the
O(n^2) baseline, then the observation "a negative running sum never helps what follows",
then the all-negative edge case handled without special-casing.

Problem
-------
Given a non-empty list of integers `nums`, return the largest sum of a contiguous, non-empty
subarray nums[i:j] (i < j).

Examples
--------
    max_subarray([3, -4, 5, -1, 2, -6, 1])  ->  6      [5, -1, 2]
    max_subarray([5, -9, 6])                ->  6      [6]
    max_subarray([3, -1, 4])                ->  6      the whole list
    max_subarray([-3, -1, -2])              ->  -1     all negative: the best single element

Constraints
-----------
1 <= len(nums) <= 10^5, -10^4 <= nums[i] <= 10^4.

Aim for
-------
O(n) time, O(1) extra space, one pass.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Brute force: every (i, j) pair with a running sum is O(n^2). Instead, ask: what is the best sum of "
    "a subarray that ENDS at index j?",
    "best_ending_at(j) = max(nums[j], best_ending_at(j - 1) + nums[j]): either extend the previous run "
    "or start fresh, whichever is larger.",
    "Keep two variables, cur (best ending here) and best (best seen anywhere). Initialize BOTH with "
    "nums[0], not 0, or an all-negative list returns 0.",
]
# <<< HIDE


def max_subarray(nums: list[int]) -> int:
    # >>> SOLUTION
    best = cur = nums[0]  # not 0: the subarray must be non-empty (matters when all are negative)
    for i in range(1, len(nums)):
        x = nums[i]
        cur = max(x, cur + x)  # extend the run ending at i - 1, or restart at i if that run is negative
        best = max(best, cur)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why it is correct: cur is the best sum of a subarray ending exactly at i (a 1-D DP with
#   cur(i) = max(x_i, cur(i - 1) + x_i)); every subarray ends somewhere, so the answer is the
#   max over i. The greedy reading: once the running sum drops below 0, any subarray that
#   includes that prefix is beaten by the same subarray without it, so restart.
#
# Complexity: O(n) time, O(1) space.
#
# Common bugs:
#   * best = cur = 0: returns 0 for all-negative input (an empty subarray is not allowed).
#   * The other common form, `cur += x; best = max(best, cur); if cur < 0: cur = 0`, is also
#     correct, but only if best is updated BEFORE the reset and starts at nums[0] (or -inf).
#     Check any variant on [-1] -> -1 and [-2, -1] -> -1.
#
# Other views worth mentioning:
#   * Prefix sums: sum(nums[i:j]) = P[j] - P[i]. The answer is max over j of P[j] - min(P[i], i < j):
#     the "best time to buy and sell stock" scan on the prefix sums.
#   * Divide and conquer, O(n log n): best of left half, right half, and the best subarray crossing
#     the middle. Worse here, but it parallelizes and it is a classic follow-up question.
#
# Follow-ups interviewers ask:
#   * Return the indices?  Remember where the current run started; record (start, i) when best
#     improves.
#   * Circular array (LeetCode 918)?  max(kadane, total - min_subarray), except when all are
#     negative (then min_subarray is the whole array): return kadane.
#   * Maximum PRODUCT subarray (LeetCode 152)?  Track both the max and the min ending here; a
#     negative number swaps them.
#   * 2-D: maximum-sum rectangle?  Fix a pair of rows, collapse the columns into sums, run Kadane:
#     O(R^2 * C).
# Related: alg68 (house robber, another best-so-far DP), alg77 (greedy scan with an invariant).
# <<< HIDE
