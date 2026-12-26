"""alg75 · Partition Equal Subset Sum  (medium · 30 min)

Pattern: 0/1 knapsack, boolean DP over reachable sums             Similar: LeetCode 416
Why it matters: the entry point to the knapsack family. The key moves are reducing the
question to "is there a subset summing to total / 2?", and the loop direction that makes
each item usable at most once. The follow-up (a bitset in one big integer) is a nice
systems-flavoured trick.

Problem
-------
Given a list `nums` of positive integers, return True if it can be split into two groups
(every element in exactly one group) whose sums are equal, and False otherwise.

Examples
--------
    can_partition([3, 1, 4, 2, 2])  ->  True      4 + 2 = 3 + 1 + 2 = 6
    can_partition([2, 3, 7])        ->  False     total 12, but no subset sums to 6
    can_partition([1, 3])           ->  False     (using 1 twice would be cheating)
    can_partition([5, 5])           ->  True

Constraints
-----------
1 <= len(nums) <= 200, 1 <= nums[i] <= 100.

Aim for
-------
O(n * S) time and O(S) space, where S = sum(nums) / 2 (pseudo-polynomial). Checking all
2^n subsets does not finish for n = 100.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "If the total is odd, the answer is False. Otherwise the question is: does some subset sum to "
    "exactly target = total // 2?",
    "Let reach[s] be True if some subset of the items processed so far sums to s. Start with "
    "reach[0] = True. Adding an item x makes s reachable if s - x was reachable before.",
    "Update reach in place with s going DOWN from target to x: going up would let the same item be "
    "used twice (reach[x] becomes True, then reach[2x] reads it in the same pass).",
]
# <<< HIDE


def can_partition(nums: list[int]) -> bool:
    # >>> SOLUTION
    total = sum(nums)
    if total % 2:
        return False  # two equal integer halves need an even total
    target = total // 2
    reach = [False] * (target + 1)  # reach[s]: some subset of the items seen so far sums to s
    reach[0] = True  # the empty subset
    for x in nums:
        # DOWNWARD: reach[s - x] is still the value from BEFORE item x, so x is used at most once.
        for s in range(target, x - 1, -1):
            if reach[s - x]:
                reach[s] = True
        if reach[target]:
            return True  # early exit: the other elements form the other half
    return reach[target]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The 2-D table this rolls up: R[i][s] = some subset of the first i items sums to s.
#   R[i][s] = R[i-1][s] (skip item i)  or  R[i-1][s - x_i] (take it, if s >= x_i).
#   Row i reads only row i - 1, so one row suffices, PROVIDED each s reads R[i-1][s - x]
#   before it is overwritten: iterating s downward guarantees that (s - x < s is visited later).
#   Iterating upward computes the UNBOUNDED version (items reusable), as in coin change (alg69).
#
# Complexity: O(n * S) time, O(S) space, S = total / 2 <= 10^4 here. Pseudo-polynomial:
#   subset sum is NP-complete, so no algorithm polynomial in the number of BITS of the input is
#   known; this one is polynomial in the numeric values.
#
# The bitset trick (say it as the follow-up): encode the whole `reach` array in one Python int,
#   bit s set <=> sum s reachable.
#     bits = 1                      # only sum 0
#     for x in nums:
#         bits |= bits << x         # every reachable s also makes s + x reachable
#     return total % 2 == 0 and (bits >> (total // 2)) & 1 == 1
#   Shifting a whole word at a time processes ~64 sums per machine operation, and the loop runs
#   in C: often 50-100x faster in Python. (In C++: std::bitset<N>.) Shifting a snapshot of the
#   old bits is what makes each item count once, the same role the downward loop plays.
#
# Common bugs:
#   * Upward inner loop: [1, 3] returns True (1 used twice to make 2).
#   * Forgetting the odd-total check, or reach[0] = True.
#   * A set of reachable sums updated while iterating over it (RuntimeError) or without a copy.
#
# Follow-ups interviewers ask:
#   * Minimum difference between the two groups (LeetCode 1049)?  Same reach array; answer
#     total - 2 * max(s <= total // 2 with reach[s]).
#   * Count subsets with sum s (LeetCode 494, "target sum")?  Replace booleans by counts:
#     ways[s] += ways[s - x], still downward.
#   * Split into k equal groups (LeetCode 698)?  Much harder: backtracking with pruning, or a
#     bitmask DP over subsets for n <= 16.
#   * Values up to 10^9 but n <= 40?  Meet in the middle: enumerate the 2^20 subset sums of each
#     half, sort one side, and binary-search complements.
# Related: alg69 (unbounded knapsack), alg62 (enumerating subsets), alg81 (bit tricks).
# <<< HIDE
