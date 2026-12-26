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


def equal_pairs(nums: list[int]) -> int:
    counts: dict[int, int] = {}  # 1. create the memory: value -> copies seen so far
    pairs = 0
    for x in nums:  # 2. walk the input once
        # 3. ask the memory first: every earlier copy of x makes one pair with this x.
        # TODO: your code here
        raise NotImplementedError
        # 4. then remember the current value: there is one more copy of x now.
        # TODO: your code here
        raise NotImplementedError
    return pairs
