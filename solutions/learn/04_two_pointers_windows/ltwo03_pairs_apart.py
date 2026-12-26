"""ltwo03 · Pairs a Fixed Distance Apart, Each Once  (easy · 8 min)

Lesson: Two pointers: which one moves, and why it is safe (learn/04_two_pointers_windows)
Kind: complete the missing lines. The loop and its two pointers are given.

Problem
-------
`nums` is sorted from small to large and may hold equal values. `d` is at least 1. Return every pair of values
`[x, y]` from `nums` with `y - x == d`. Each pair of values is reported once, however many copies of `x` and
`y` the list holds, and the pairs come in increasing order of `x`.

Both pointers start on the left and walk to the right: `i` stands on the smaller value of a pair and `j` on
the larger one. (Closing in from the two ends has no safe move for a difference: when the two ends are too
far apart, either of them could still be right with another partner.)

Examples
--------
    pairs_apart([1, 3, 4, 6, 9], 3)       ->  [[1, 4], [3, 6], [6, 9]]
    pairs_apart([2, 2, 5, 5, 5, 8], 3)    ->  [[2, 5], [5, 8]]      (each pair of values once)
    pairs_apart([-4, -1, 0, 3], 4)        ->  [[-4, 0], [-1, 3]]
    pairs_apart([1, 2, 4, 8], 5)          ->  []
    pairs_apart([7], 2)                   ->  []
    pairs_apart([], 2)                    ->  []

Aim for
-------
O(n) time and O(1) extra space besides the list that is returned. No set and no dict.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Too close together: run the safety check for both candidates. If `nums[j]` left, who would be left for "
    "it? Values of `i` further right, which are larger, so the difference gets smaller still. If `nums[i]` "
    "left, a larger `nums[j]` could still be exactly `d` away from it.",
    "So when `diff < d`, `nums[j]` cannot reach `d` with any partner that is left: `j += 1`.",
    "Too far apart is the mirror image. Every `j` still to come is at least as large, so the difference from "
    "`nums[i]` only grows: `i += 1`.",
    "The skip: after a match both pointers have moved one step. While `nums[j]` equals its left neighbour "
    "`nums[j - 1]`, it is a copy of the value that was reported: `while j < len(nums) and nums[j] == nums[j - 1]: "
    "j += 1`.",
]
# <<< HIDE


def pairs_apart(nums: list[int], d: int) -> list[list[int]]:
    out: list[list[int]] = []
    i, j = 0, 1  # both start on the left: i stands on the smaller value of a pair, j on the larger
    while j < len(nums):
        diff = nums[j] - nums[i]  # 1. look at the current pair
        if diff < d:
            # 2. too close together. Who leaves? The one whose difference can only get smaller with the
            #    partners that are left for it. Move its pointer one step to the right.
            # >>> SOLUTION
            j += 1  # every i still to come is at least as large, so nums[j] can never be d away
            # <<< SOLUTION
        elif diff > d:
            # 2. too far apart. Ask again: whose difference can only get larger from here on?
            # >>> SOLUTION
            i += 1  # every j still to come is at least as large, so nums[i] can never be d away
            # <<< SOLUTION
        else:
            out.append([nums[i], nums[j]])  # a match: report it, and both values leave
            i += 1
            j += 1
            # 3. skip equal neighbours: step past the copies of the value that j stood on a moment ago.
            # >>> SOLUTION
            while j < len(nums) and nums[j] == nums[j - 1]:
                j += 1
            # <<< SOLUTION
    return out


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space besides the output. Each pointer only moves to the right, and the
#   inner while moves j as well, so there are at most about 2n moves in all.
# The twist: the two pointers do not close in. They walk the same way, and the safety check still decides
#   every move. Too close: nums[j] leaves, because every i that is left is larger. Too far: nums[i] leaves.
# Why i can never pass j: i moves alone only when the difference is larger than d, so nums[i] < nums[j] and
#   i < j. When i == j the difference is 0, which is smaller than d, and j moves on. That is why d >= 1 matters:
#   with d == 0 the loop would have to tell "two copies" from "one value compared with itself".
# Why skipping copies of nums[j] is enough: the next j stands on a larger value. If i still stands on a copy of
#   the old x, the pair is now too far apart and i moves on without a match.
# Lesson hash1 solved "two values that differ by k" on unsorted data with a dict: O(n) time and O(n) memory.
#   Here the sorted order replaces the dict.
# A set of tuples would also remove the repeats, at the price of O(n) memory. Skipping neighbours is the
#   answer that shows where the repeats come from.
# <<< HIDE
