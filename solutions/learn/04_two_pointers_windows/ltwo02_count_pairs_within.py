"""ltwo02 · Count the Pairs Within a Limit  (easy · 15 min)

Lesson: Two pointers: close in from both ends (learn/04_two_pointers_windows)
Kind: write it yourself.

Problem
-------
`nums` is sorted from small to large and may hold equal values. Return how many pairs of positions `(i, j)`
with `i < j` have a sum of at most `limit`, that is `nums[i] + nums[j] <= limit`.

Pairs are counted by position, so equal values at different positions make different pairs.

Examples
--------
    count_pairs_within([1, 3, 4, 6, 9, 12], 10)   ->  7
    count_pairs_within([2, 2, 2], 4)              ->  3     (every two positions)
    count_pairs_within([5, 6, 7], 10)             ->  0
    count_pairs_within([-4, -1, 3], 0)            ->  2     (-4 with -1, and -4 with 3)
    count_pairs_within([8], 100)                  ->  0     (one value is not a pair)
    count_pairs_within([], 5)                     ->  0

Constraints
-----------
0 <= len(nums) <= 2 * 10^5. Values are integers and may be negative. `nums` is in non-decreasing order.

Aim for
-------
O(n) time and O(1) extra space. The answer itself can be about n^2 / 2, so there is no time to find the pairs
one at a time.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Start as in the lesson: `lo` at the smallest value, `hi` at the largest, and look at their sum. Then ask "
    "what that one sum says about the other pairs of `lo`, or of `hi`.",
    "If `nums[lo] + nums[hi]` is over the limit, `nums[hi]` is over the limit with every partner between the "
    "pointers. `hi` is finished and nothing is counted: `hi -= 1`.",
    "If the sum fits, `nums[hi]` was the LARGEST partner of `nums[lo]`. So every position from `lo + 1` to "
    "`hi` fits with `lo` as well. How many positions is that?",
    "`count += hi - lo`, then `lo += 1`: every pair that contains `lo` has now been counted, all at once.",
]
# <<< HIDE


def count_pairs_within(nums: list[int], limit: int) -> int:
    # >>> SOLUTION
    lo, hi = 0, len(nums) - 1
    count = 0
    while lo < hi:
        if nums[lo] + nums[hi] <= limit:
            # nums[hi] is the largest partner of nums[lo]. If it fits, so does every position
            # from lo + 1 to hi: that is hi - lo pairs, counted without looking at them.
            count += hi - lo
            lo += 1
        else:
            hi -= 1  # too much even with the smallest partner: no pair with hi fits
    return count
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (n - 1 rounds), O(1) extra space.
# The twist: one look settles a whole position, as in the lesson, but here "settled" means counted. When the two
#   ends fit, lo fits with everything between the pointers, so the count grows by hi - lo in one step.
# Why counting pair by pair cannot work: on [1, 1, ..., 1] with limit 2 the answer is n(n - 1)/2. For n = 200,000
#   that is about 2 * 10^10, so any loop that adds 1 per pair is far too slow.
# A second correct solution is a binary search per value (bisect_right for limit - nums[i], to the right of i):
#   O(n log n) time, O(1) space. Say it if you think of it first, then use the order of BOTH ends to drop the log.
# Strictly below the limit: change `<=` to `<`. Pairs ABOVE the limit: count them when the sum is too large
#   (`count += hi - lo`, then `hi -= 1`), or subtract this answer from n(n - 1)/2.
# The same step is the inside of "count the triples within a limit": fix one value, count pairs in the rest.
# <<< HIDE
