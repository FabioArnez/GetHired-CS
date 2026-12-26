"""alg62 · Subsets  (medium · 20 min)

Pattern: backtracking (choose -> explore -> un-choose)          Similar: LeetCode 78
Why it matters: the smallest complete backtracking problem. Once the choose / explore /
un-choose rhythm is automatic here, permutations, combination sums and grid searches are
small variations. Interviewers also use it to check that you can reason about output size.

Problem
-------
Given a list `nums` of distinct integers, return every subset of it (the power set) as a
list of lists. Each subset must appear exactly once, and the empty subset is included.
Neither the order of the subsets nor the order of the elements inside a subset matters.
Do not modify `nums`.

Examples
--------
    subsets([1, 2, 3])  ->  [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]   (any order)
    subsets([0])        ->  [[], [0]]
    subsets([])         ->  [[]]

Constraints
-----------
0 <= len(nums) <= 16, the values are distinct integers.

Aim for
-------
O(n * 2^n) time. That is optimal: there are 2^n subsets and writing them out costs about
n/2 per subset. Write the recursive backtracking version; be ready to describe the
iterative and the bitmask versions too.
"""

from __future__ import annotations


def subsets(nums: list[int]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
