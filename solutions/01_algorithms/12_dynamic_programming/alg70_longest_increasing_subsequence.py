"""alg70 · Longest Increasing Subsequence  (medium · 30 min)

Pattern: DP "ending at i" (O(n^2)), then patience sorting + binary search (O(n log n))
                                                                 Similar: LeetCode 300
Why it matters: a two-stage question. The O(n^2) DP tests whether you can define a state
("the best subsequence ENDING at i"); the O(n log n) follow-up tests whether you can find a
monotone invariant to binary-search on. Interviewers routinely ask "can you do better?".

Problem
-------
A subsequence keeps some elements of `nums` in their original order (not necessarily
contiguous). It is strictly increasing if every element is larger than the previous one.
Return the length of the longest strictly increasing subsequence (0 for an empty list).
Write it twice:

  * lis_length_dp(nums)    the O(n^2) dynamic programme.
  * lis_length_fast(nums)  the O(n log n) version (stretch goal: {{`bisect` :: `lower_bound` :: `partition_point`}} is allowed).

Examples
--------
    lis_length_dp([5, 1, 6, 2, 7, 3, 8])  ->  4      e.g. 1, 2, 3, 8 or 5, 6, 7, 8
    lis_length_dp([4, 10, 4, 3, 8, 9])    ->  3      4, 8, 9
    lis_length_dp([7, 7, 7, 7])           ->  1      strictly increasing: equal values do not chain
    lis_length_dp([])                     ->  0
    (lis_length_fast returns the same values.)

Constraints
-----------
0 <= len(nums) <= 2 * 10^4 for lis_length_fast (2000 for lis_length_dp), values fit in
a 64-bit int.

Aim for
-------
lis_length_dp: O(n^2) time, O(n) space. lis_length_fast: O(n log n) time, O(n) space; the
tests time it on 20000 elements (an O(n^2) loop takes many seconds there).
"""

from __future__ import annotations

# >>> HIDE
from bisect import bisect_left

HINTS = [
    "O(n^2): let end[i] = length of the longest increasing subsequence that ENDS at index i. "
    "Which earlier j can it extend?",
    "end[i] = 1 + max(end[j] for j < i if nums[j] < nums[i]) (or 1 if there is none). The answer is "
    "max(end), not end[-1].",
    "O(n log n): keep tails[k] = the smallest possible last value of an increasing subsequence of "
    "length k + 1. tails is sorted, so for each x find with {{bisect_left :: lower_bound :: "
    "partition_point(|&t| t < x)}} the first tail >= x.",
    "If that position is len(tails), append x (a longer subsequence); otherwise overwrite tails[pos] "
    "= x (same length, smaller tail). The answer is len(tails).",
]
# <<< HIDE


def lis_length_dp(nums: list[int]) -> int:
    # >>> SOLUTION
    n = len(nums)
    if n == 0:
        return 0
    end = [1] * n  # end[i] = length of the longest increasing subsequence ending AT index i
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i] and end[j] + 1 > end[i]:  # strict <: equal values do not chain
                end[i] = end[j] + 1
    return max(end)  # the best subsequence can end anywhere
    # <<< SOLUTION


def lis_length_fast(nums: list[int]) -> int:
    # >>> SOLUTION
    # tails[k] = smallest last value of any increasing subsequence of length k + 1 seen so far.
    # Invariant: tails is strictly increasing, so we can binary-search it.
    tails: list[int] = []
    for x in nums:
        pos = bisect_left(tails, x)  # first tail >= x; bisect_left keeps the order STRICT
        if pos == len(tails):
            tails.append(x)  # x extends the longest subsequence found so far
        else:
            tails[pos] = x  # same length pos + 1, but ending lower: easier to extend later
    return len(tails)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why "ending at i": "the longest increasing subsequence among the first i elements" is not
#   enough to extend, because you also need to know its LAST value. Fixing the end index
#   fixes the last value, which makes the transition checkable. Hence the answer is max(end).
#
# Why the fast version is correct (patience sorting): tails[k] only ever decreases, and
#   tails stays strictly increasing (a subsequence of length k + 2 contains one of length
#   k + 1 that ends lower). Each x either starts a new longest length or improves one tail.
#   CAREFUL: `tails` is NOT itself an increasing subsequence of nums (for [3, 4, 1] it ends as
#   [1, 4]); only its length is meaningful. To reconstruct a subsequence, store for each x
#   the index of its predecessor (the element at tails[pos - 1] when x was placed) and walk
#   back from the last tail.
#
# bisect_left vs bisect_right: bisect_left replaces an equal tail, so [7, 7, 7] gives 1
#   (strict). bisect_right would append equal values and compute the longest NON-DECREASING
#   subsequence instead: 3.
#
# Complexity: dp O(n^2) time, O(n) space; fast O(n log n) time, O(n) space.
#
# Follow-ups interviewers ask:
#   * Number of longest increasing subsequences (LeetCode 673)?  In the O(n^2) DP also keep
#     count[i]; when end[j] + 1 == end[i], add count[j]; when it beats it, reset.
#   * Russian doll envelopes (LeetCode 354)?  Sort by width ascending and height DESCENDING,
#     then LIS on heights (the descending tie-break stops equal widths from nesting).
#   * Longest non-decreasing?  bisect_right.
#   * Minimum deletions to make the array sorted?  n - (longest non-decreasing subsequence).
# Related: alg71 (LCS: LIS of nums equals the LCS of nums and sorted(set(nums))).
# <<< HIDE
