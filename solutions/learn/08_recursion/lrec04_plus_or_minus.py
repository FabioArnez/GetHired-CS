"""lrec04 · Plus or Minus  (easy · 15 min)

Lesson: Recursion that branches: the tree of calls and its cost (learn/08_recursion)
Kind: write it yourself.

Problem
-------
Write a `+` or a `-` in front of every number of `nums`, then add up the signed numbers. In how many ways
can the signs be chosen so that the result is exactly `target`?

Every number gets a sign, a 0 too: `+0` and `-0` count as two different ways. For an empty list there is one
way to choose the signs (there is nothing to choose), and its result is 0.

You will want a second function with more parameters (the position of the number it decides about, for
one), which `count_sign_ways` calls once to start the recursion. Write it above `count_sign_ways`.

Examples
--------
    count_sign_ways([1, 2, 3], 0)     ->  2     (+1 +2 -3  and  -1 -2 +3)
    count_sign_ways([1, 1, 1, 1], 2)  ->  4     (one of the four 1s gets the minus)
    count_sign_ways([5], 5)           ->  1
    count_sign_ways([5], 3)           ->  0
    count_sign_ways([0, 0], 0)        ->  4
    count_sign_ways([], 0)            ->  1

Constraints
-----------
0 <= len(nums) <= 16, 0 <= nums[i] <= 100, -2000 <= target <= 2000.

Aim for
-------
One level of the tree of calls for each number and two branches on each level: 2^n leaves for n numbers,
with a stack n + 1 frames deep. Say that count aloud, and say why the limit n <= 16 makes it acceptable.
Pass a position down, not a slice.

Similar: LeetCode 494
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "One decision for each number: plus or minus. So the tree has one level for each number and two branches at every call.",
    "Give the recursive function a position i: it counts the ways to sign the numbers from position i on. What else must a call know?",
    "Pass down the target that is still to be reached: with a plus in front of nums[i] the rest must add up to target - nums[i], with a minus to target + nums[i].",
    "Base case: i == len(nums). Nothing is left to sign, so that is one way if the target that is left is 0, and no way otherwise. Add the answers of the two branches.",
]


def _ways_from(nums: list[int], i: int, target: int) -> int:
    """The promise: the number of ways to sign nums[i], nums[i + 1], ... so that they add up to `target`."""
    if i == len(nums):  # base case: every number has its sign
        if target == 0:
            return 1  # a leaf that hit the target: one way
        return 0
    plus = _ways_from(nums, i + 1, target - nums[i])  # choice 1: + nums[i], the rest must make up the difference
    minus = _ways_from(nums, i + 1, target + nums[i])  # choice 2: - nums[i]
    return plus + minus  # one step: the ways of both branches


# <<< HIDE


def count_sign_ways(nums: list[int], target: int) -> int:
    # >>> SOLUTION
    return _ways_from(nums, 0, target)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: every number doubles the number of branches, so 2^n leaves and 2^(n+1) - 1 calls: O(2^n) time.
#   The stack holds one path of the tree: n + 1 frames, O(n) extra space. With n <= 16 that is 131 071 calls.
# The twists, compared with the rucksack of the lesson: both branches use the number (there is no "skip"),
#   nothing can be pruned (a later minus may still repair a total that is too large), and a leaf is worth
#   1 or 0 depending on a test, where every leaf of the rucksack tree counted.
# What a call passes down: here the target that is left. Passing the running total instead, and comparing it
#   with the target in the base case, is the same tree.
# Zeros: +0 and -0 are two branches that both reach the target, so each 0 doubles the answer. Nothing special
#   is needed for it, as long as the base case sits at i == len(nums) and not at "target reached".
# Does the tree repeat work? Yes, when different sign choices arrive at the same (i, target): [1, 1, ...]
#   reaches (2, target) by +1 -1 and by -1 +1. Remembering the answer for each pair (i, target) is the step
#   to dynamic programming, and it is how this problem is solved for n = 1000.
# <<< HIDE
