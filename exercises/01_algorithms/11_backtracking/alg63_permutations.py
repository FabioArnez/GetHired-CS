"""alg63 · Permutations  (medium · 20 min)

Pattern: backtracking with a `used` array                      Similar: LeetCode 46
Why it matters: the second backtracking shape. Subsets pick a set (order irrelevant);
permutations pick an order, so every unused element is a candidate at every level. The same
skeleton enumerates orderings in brute-force planning and scheduling baselines.

Problem
-------
Given a list `nums` of distinct integers, return all orderings (permutations) of it as a
list of lists. Each permutation appears exactly once; the order of the permutations does
not matter. The empty list has exactly one permutation, the empty one: return [[]].
Do not modify `nums`, and do not use itertools.permutations (the tests use it as the
reference).

Examples
--------
    permutations([1, 2, 3])  ->  [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    permutations([0, 1])     ->  [[0, 1], [1, 0]]
    permutations([7])        ->  [[7]]

Constraints
-----------
0 <= len(nums) <= 8, the values are distinct integers.

Aim for
-------
O(n * n!) time (optimal: n! permutations of length n to write out), O(n) extra space
besides the output. Checking membership with `x in path` works but costs O(n) per check:
use a boolean `used` list.
"""

from __future__ import annotations


def permutations(nums: list[int]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
