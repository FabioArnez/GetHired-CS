"""alg07 · Longest Consecutive Sequence  (medium · 25 min)

Pattern: hash set + "only start counting at the start of a run"        Similar: LeetCode 128
Why it matters: the obvious answer is to sort (O(n log n)). Getting O(n) needs one small but
deep observation, and then an amortised-complexity argument ("the inner loop is nested but the
total work is still O(n)"), which is exactly the kind of reasoning interviewers probe.

Problem
-------
Given an unsorted list of integers `nums`, return the length of the longest run of consecutive
integers v, v+1, ..., v+L-1 that all appear in nums (at any positions). Duplicates count once.
An empty list gives 0.

Examples
--------
    longest_consecutive([9, 1, -1, 8, 0, 7, 3])   ->  3      (7, 8, 9  and  -1, 0, 1)
    longest_consecutive([5, 5, 6, 6, 7])          ->  3      (duplicates count once)
    longest_consecutive([10, 30, 20])             ->  1
    longest_consecutive([])                       ->  0

Constraints
-----------
0 <= len(nums) <= 10^5, -10^9 <= nums[i] <= 10^9.

Aim for
-------
O(n) time and O(n) space. Explain why the total number of inner-loop steps is at most n.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Sorting then scanning gives O(n log n). For O(n), put everything in a set so 'is v + 1 present?' is O(1).",
    "Walking up from EVERY value repeats work: from 3 you walk 3, 4, 5 and from 4 you walk 4, 5 again. "
    "Which values are worth starting from?",
    "Only start from v if v - 1 is NOT in the set (v starts a run). Then walk v + 1, v + 2, ... while present. "
    "Iterate over the set, not the list, so duplicates of a start do not repeat the walk.",
]
# <<< HIDE


def longest_consecutive(nums: list[int]) -> int:
    # >>> SOLUTION
    present = set(nums)
    best = 0
    for v in present:  # the set, not nums: a repeated run start must not repeat the walk
        if v - 1 in present:
            continue  # v is inside a run; the walk from the run's start will count it
        length = 1
        while v + length in present:
            length += 1
        best = max(best, length)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space. The while loop only runs from run starts, and each value
#   is stepped over by exactly one walk (the one from its run's start), so the total number of
#   inner steps over the whole loop is at most the number of distinct values. Amortised
#   analysis: bound the TOTAL work, not the work per outer iteration.
# The two O(n^2) traps (both caught by the tests):
#   * Walking up from every value, without the "v - 1 not present" check: a single run of
#     length n costs n + (n-1) + ... = O(n^2).
#   * Iterating over `nums` instead of the set: if the start value appears n times, you walk
#     the same run n times.
# Sorting alternative: sort, then scan counting runs, skipping equal neighbours: O(n log n)
#   time, O(1) extra if you may sort in place. Perfectly fine to present first.
# Union-find alternative: union v with v + 1 when both present; the answer is the largest
#   component. Also ~O(n), more code; good to mention if the interviewer likes graphs.
# Follow-ups:
#   * Return the run itself: remember the best start v; answer is range(v, v + best).
#   * Streaming inserts with queries: maintain run boundaries in a dict (left end -> right
#     end and vice versa), merging on each insert, O(1) amortised.
#   * Longest consecutive path in a binary tree (07_trees): same idea on a different structure.
# Related: alg02 (set membership), 12_dynamic_programming for "longest increasing subsequence"
#   (different problem: order matters there).
# <<< HIDE
