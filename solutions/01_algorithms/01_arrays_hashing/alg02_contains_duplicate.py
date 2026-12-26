"""alg02 · Contains Duplicate  (easy · 10 min)

Pattern: hash set membership, early exit          Similar: LeetCode 217
Why it matters: the smallest possible "trade memory for time" problem. What is being tested is
whether you list the options (nested loops, sorting, a set) with their costs, pick one for a
reason, and mention the space trade-off without being asked.

Problem
-------
Given a list of integers `nums`, return True if some value appears at least twice, and False
if all values are distinct. Do not modify `nums`.

Examples
--------
    contains_duplicate([4, 1, 7, 1])   ->  True
    contains_duplicate([4, 1, 7])      ->  False
    contains_duplicate([])             ->  False

Constraints
-----------
0 <= len(nums) <= 10^5, -10^9 <= nums[i] <= 10^9.

Aim for
-------
O(n) time and O(n) extra space, stopping at the first repeat. Be ready to give the
O(n log n) time / O(1) extra space alternative.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Brute force compares every pair: O(n^2). What question do you ask about each new element?",
    "'Have I seen this value before?' is a membership test. Which structure answers it in O(1)?",
    "Walk the list with a set `seen`: if x in seen, return True; otherwise add it. Return False at the end.",
]
# <<< HIDE


def contains_duplicate(nums: list[int]) -> bool:
    # >>> SOLUTION
    seen: set[int] = set()
    for x in nums:
        if x in seen:  # O(1) average: hash lookup
            return True  # early exit: no need to look at the rest
        seen.add(x)
    return False
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Three answers, in the order to say them:
#   1. Nested loops over pairs: O(n^2) time, O(1) space. Correct, too slow for 10^5.
#   2. Sort a copy, then compare neighbours: O(n log n) time; O(1) extra if you may sort in
#      place (you may not here: sorted(nums) makes a copy; nums.sort() would mutate the caller's list).
#   3. Hash set: O(n) average time, O(n) space, early exit on the first repeat.
# One-liner: len(set(nums)) != len(nums). Same big-O, but always builds the whole set (no early
#   exit). Fine to mention; interviewers usually want the loop to see you reason.
# Worst case of hashing: adversarial inputs can make a hash table degrade to O(n) per lookup;
#   Python randomises str hashes for this reason (ints are not randomised). Rarely asked,
#   good to know.
# Follow-ups:
#   * Duplicate within distance k (|i - j| <= k, LeetCode 219): keep a dict value -> last
#     index, or a set of the last k values (sliding window, 03_sliding_window).
#   * Values within t and indices within k (LeetCode 220): bucket values by width t + 1; only
#     the same and the two neighbouring buckets can match. O(n).
#   * Data too big for memory: external sort then scan, or a Bloom filter for a probabilistic
#     "maybe seen" (false positives, no false negatives) followed by an exact check.
#   * Values in 1..n with one duplicate and O(1) space: Floyd's cycle detection on i -> nums[i]
#     (LeetCode 287).
# Related: alg01 (dict of seen values), alg03 (counting).
# <<< HIDE
