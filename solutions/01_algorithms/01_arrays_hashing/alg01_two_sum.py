"""alg01 · Two Sum  (easy · 15 min)

Pattern: hash map (value -> index)          Similar: LeetCode 1
Why it matters: the warm-up of countless loops. The real test is whether you state the
O(n^2) brute force, then trade memory for time with a dictionary, out loud.

Problem
-------
Given a list of integers `nums` and an integer `target`, return the indices `[i, j]`
with `i < j` such that `nums[i] + nums[j] == target`. Exactly one valid pair exists.
You may not use the same element twice (but equal values at different indices are fine).

Examples
--------
    two_sum([2, 7, 11, 15], 9)   ->  [0, 1]
    two_sum([3, 2, 4], 6)        ->  [1, 2]
    two_sum([3, 3], 6)           ->  [0, 1]

Constraints
-----------
2 <= len(nums) <= 10^5, values and target fit in a 64-bit int.

Aim for
-------
O(n) time, O(n) extra space, one pass.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Brute force: try every pair (i, j) — O(n^2). What do you look up over and over?",
    "For each x you need to know: have I already seen target - x, and at which index?",
    "Scan once; before storing x in {{a dict {value: index} :: an unordered_map from value to index "
    ":: a HashMap from value to index}}, check whether target - x is already in it.",
]
# <<< HIDE


def two_sum(nums: list[int], target: int) -> list[int]:
    # >>> SOLUTION
    seen: dict[int, int] = {}  # value -> index where we saw it
    for j, x in enumerate(nums):
        i = seen.get(target - x)
        if i is not None:
            return [i, j]
        seen[x] = j  # store after the check, so an element never pairs with itself
    raise ValueError("no pair sums to target")
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space.
# Why check before inserting: with [3, 3] and target 6 we must pair index 0 with 1,
#   and with [3] and target 6 we must not pair index 0 with itself.
# Follow-ups interviewers like:
#   * Input sorted?  Two pointers from both ends: O(n) time, O(1) space (see alg10).
#   * Return all pairs / count pairs?  Count values with a Counter; watch x == target - x.
#   * Streaming input?  The same dict works online.
# <<< HIDE
