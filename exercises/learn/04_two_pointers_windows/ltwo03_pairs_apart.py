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


def pairs_apart(nums: list[int], d: int) -> list[list[int]]:
    out: list[list[int]] = []
    i, j = 0, 1  # both start on the left: i stands on the smaller value of a pair, j on the larger
    while j < len(nums):
        diff = nums[j] - nums[i]  # 1. look at the current pair
        if diff < d:
            # 2. too close together. Who leaves? The one whose difference can only get smaller with the
            #    partners that are left for it. Move its pointer one step to the right.
            # TODO: your code here
            raise NotImplementedError
        elif diff > d:
            # 2. too far apart. Ask again: whose difference can only get larger from here on?
            # TODO: your code here
            raise NotImplementedError
        else:
            out.append([nums[i], nums[j]])  # a match: report it, and both values leave
            i += 1
            j += 1
            # 3. skip equal neighbours: step past the copies of the value that j stood on a moment ago.
            # TODO: your code here
            raise NotImplementedError
    return out
