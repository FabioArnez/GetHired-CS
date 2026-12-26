"""lhash05 · How Many Negatives in Each Range  (easy · 10 min)

Lesson: Running totals and a memory (learn/03_hashing)
Kind: complete the missing lines. The two loops are given.

Problem
-------
`nums` is a list of integers. Each question is a pair `(lo, hi)` with `0 <= lo <= hi < len(nums)`. Here both
ends are INCLUDED, so the question is about the positions lo, lo + 1, ..., hi.

For every question, work out how many of the values at those positions are negative (below zero). Return the
answers as a list, in the order of the questions.

Examples
--------
    nums = [4, -1, -7, 0, -2]
    negatives_in_ranges(nums, [(0, 4), (1, 2), (3, 3), (4, 4)])   ->  [3, 2, 0, 1]
    negatives_in_ranges(nums, [(0, 0), (2, 3)])                   ->  [0, 1]
    negatives_in_ranges(nums, [])                                 ->  []

Aim for
-------
O(n + q) time for n values and q questions: build one table, then one subtraction per question.
O(n) extra space.
"""

from __future__ import annotations


def negatives_in_ranges(nums: list[int], questions: list[tuple[int, int]]) -> list[int]:
    # 1. build the table once: prefix[k] = how many of the first k values are negative
    prefix = [0]  # none of the first 0 values is negative
    for x in nums:
        # add the next entry: the previous entry, plus 1 if x is negative
        # TODO: your code here
        raise NotImplementedError

    # 2. subtract two entries: one subtraction answers one question
    answers: list[int] = []
    for lo, hi in questions:
        # append the count for positions lo..hi, both included
        # TODO: your code here
        raise NotImplementedError
    return answers
