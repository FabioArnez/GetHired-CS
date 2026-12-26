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


def count_sign_ways(nums: list[int], target: int) -> int:
    # TODO: your code here
    raise NotImplementedError
