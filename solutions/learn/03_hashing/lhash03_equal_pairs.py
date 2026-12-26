"""lhash03 · Count the Pairs of Equal Values  (easy · 8 min)

Lesson: Counting and grouping (learn/03_hashing)
Kind: complete the missing lines. The loop is given.

Problem
-------
Return how many pairs of positions `(i, j)` with `i < j` hold equal values, that is `nums[i] == nums[j]`.

Three copies of a value make three pairs, four copies make six: every two copies form a pair.

Examples
--------
    equal_pairs([5, 2, 5, 5])      ->  3     (positions 0 and 2, 0 and 3, 2 and 3)
    equal_pairs([4, 4])            ->  1
    equal_pairs([1, 2, 3])         ->  0
    equal_pairs([7, 1, 7, 1, 1])   ->  4     (one pair of 7s, three pairs of 1s)
    equal_pairs([])                ->  0

Aim for
-------
O(n) time, O(n) extra space, one pass.

Similar: LeetCode 1512
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Stand at x. Which earlier positions make a pair with this one? Exactly the earlier copies of x.",
    "So part 3 asks the memory how many copies of x came before, and adds that number to `pairs`: "
    "`pairs += counts.get(x, 0)`.",
    "Part 4 stores one more copy: `counts[x] = counts.get(x, 0) + 1`. It comes after the question, "
    "or every value would be paired with itself.",
]
# <<< HIDE


def equal_pairs(nums: list[int]) -> int:
    counts: dict[int, int] = {}  # 1. create the memory: value -> copies seen so far
    pairs = 0
    for x in nums:  # 2. walk the input once
        # 3. ask the memory first: every earlier copy of x makes one pair with this x.
        # >>> SOLUTION
        pairs += counts.get(x, 0)
        # <<< SOLUTION
        # 4. then remember the current value: there is one more copy of x now.
        # >>> SOLUTION
        counts[x] = counts.get(x, 0) + 1
        # <<< SOLUTION
    return pairs


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(m) space for m distinct values (at most n).
# The twist: the count is used during the pass, not after it. Each value is paired with the copies
#   that came before it, so every pair is counted exactly once, at its right-hand position.
# Asking before storing matters here too: with the two lines swapped, a single value would count
#   itself and [4] would give 1.
# The other route: count everything first, then add c * (c - 1) // 2 for each count c (the number
#   of ways to choose two of c copies). Same answer, two passes; it is the same sum 0 + 1 + ... + (c - 1).
# The brute force compares all pairs, O(n^2): 100,000 equal values would need about 5 * 10^9 comparisons.
# <<< HIDE
