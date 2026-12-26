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

# >>> HIDE
HINTS = [
    "The table does not have to add up the values themselves. Here `prefix[k]` is how many of the first k "
    "values are negative, so each value adds 1 or 0 to the running total.",
    "Building: `prefix.append(prefix[-1] + (1 if x < 0 else 0))`.",
    "With the usual table, `prefix[j] - prefix[i]` covers positions i up to j - 1. This question includes "
    "position hi. Which j makes hi the last position covered?",
    "The answer to one question is `prefix[hi + 1] - prefix[lo]`.",
]
# <<< HIDE


def negatives_in_ranges(nums: list[int], questions: list[tuple[int, int]]) -> list[int]:
    # 1. build the table once: prefix[k] = how many of the first k values are negative
    prefix = [0]  # none of the first 0 values is negative
    for x in nums:
        # add the next entry: the previous entry, plus 1 if x is negative
        # >>> SOLUTION
        prefix.append(prefix[-1] + (1 if x < 0 else 0))
        # <<< SOLUTION

    # 2. subtract two entries: one subtraction answers one question
    answers: list[int] = []
    for lo, hi in questions:
        # append the count for positions lo..hi, both included
        # >>> SOLUTION
        answers.append(prefix[hi + 1] - prefix[lo])
        # <<< SOLUTION
    return answers


# >>> HIDE
# Notes
# -----
# Complexity: O(n) to build the table, O(1) per question, O(n) extra space. Counting each range
#   directly is O(n) per question, so O(n * q) in total.
# Twist 1: a running total can count anything you can mark with 1 or 0 ("is negative", "is even",
#   "is a vowel"). The subtraction then gives the number of marked values in the range.
# Twist 2: the ends. `prefix[j] - prefix[i]` is the range of the slice nums[i:j], which stops before
#   j. A range that includes hi is the slice nums[lo:hi + 1], hence prefix[hi + 1] - prefix[lo].
#   Writing prefix[hi] - prefix[lo] loses the last position; prefix[hi] - prefix[lo - 1] is wrong at
#   lo = 0, where the index -1 silently reads the LAST entry of the table.
# The leading 0 is what makes lo = 0 work without a special case.
# <<< HIDE
