"""lhash02 · A Value and Its Double  (easy · 15 min)

Lesson: Have I seen this before? (learn/03_hashing)
Kind: write it yourself.

Problem
-------
Return two positions `[i, j]` with `i < j` such that one of the two values is exactly twice the other
(`nums[i] == 2 * nums[j]` or `nums[j] == 2 * nums[i]`). Return `None` if there is no such pair.

If several pairs qualify, return any one of them.

Examples
--------
    value_and_double([7, 3, 10, 6])   ->  [1, 3]   (6 is twice 3)
    value_and_double([8, 1, 4])       ->  [0, 2]   (8 is twice 4)
    value_and_double([3, 1, 7, 11])   ->  None
    value_and_double([0, 5, 0])       ->  [0, 2]   (0 is twice 0, at two different positions)
    value_and_double([0, 5])          ->  None     (a single 0 is not a pair)

Constraints
-----------
0 <= len(nums) <= 10^5. Values are integers and may be negative.

Aim for
-------
O(n) time, O(n) extra space, one pass.

Similar: LeetCode 1346
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Standing at x, two earlier values would complete a pair: the double of x, and the half of x.",
    "The answer needs positions, so the memory is a dict from value to position.",
    "Half of x is only a candidate when x is even: check `x % 2 == 0` before looking up `x // 2`.",
    "Ask about `2 * x` and `x // 2` first, then store `where[x] = j`. That order also handles the zeros.",
]
# <<< HIDE


def value_and_double(nums: list[int]) -> list[int] | None:
    # >>> SOLUTION
    where: dict[int, int] = {}  # value -> a position where it was seen
    for j, x in enumerate(nums):
        if 2 * x in where:
            return [where[2 * x], j]
        if x % 2 == 0 and x // 2 in where:
            return [where[x // 2], j]
        where[x] = j  # after the questions, so a single 0 never pairs with itself
    return None
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space.
# Two questions per value, because the current value can be the larger or the smaller one of the pair.
# Why `x % 2 == 0`: 7 // 2 is 3 in Python, and 3 is not half of 7. Without the check, [3, 7] would be reported.
# Negative values work unchanged: -4 // 2 is -2, and 2 * -2 is -4.
# The brute force is two nested loops over all pairs, O(n^2). Say it first, then make this trade.
# <<< HIDE
