"""alg11 · 3Sum  (medium · 30 min)

Pattern: sort, fix one element, two pointers on the rest, skip duplicates     Similar: LeetCode 15
Why it matters: a classic that combines sorting, the alg10 walk and careful duplicate
handling. Most failed attempts are not about the idea but about duplicates: returning the same
triplet twice, or skipping a valid one. A clean dedup strategy is what is being assessed.

Problem
-------
Given a list of integers `nums`, return all distinct triplets [a, b, c] such that a, b and c
come from three different positions of nums and a + b + c == 0. Two triplets are the same if
they contain the same values (as multisets), so each must appear only once in the output.
The order of the triplets and the order inside each triplet do not matter.

Examples
--------
    three_sum([-2, 0, 1, 1, 2, -1])   ->  [[-2, 0, 2], [-2, 1, 1], [-1, 0, 1]]   (any order)
    three_sum([0, 0, 0, 0])           ->  [[0, 0, 0]]
    three_sum([1, 2, -4])             ->  []

Constraints
-----------
0 <= len(nums) <= 3000, -10^5 <= nums[i] <= 10^5.

Aim for
-------
O(n^2) time, O(1) extra space besides the sort and the output. No set of tuples to
deduplicate at the end (say why that is a weaker answer).
"""

from __future__ import annotations


def three_sum(nums: list[int]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
