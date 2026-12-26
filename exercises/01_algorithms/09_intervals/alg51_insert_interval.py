"""alg51 · Insert an Interval  (medium · 25 min)

Pattern: one linear sweep in three phases (before / overlapping / after)   Similar: LeetCode 57
Why it matters: exploiting an input that is ALREADY sorted instead of re-sorting. The
three-phase loop is a clean way to structure the boundary conditions, which is where
interval code usually breaks.

Problem
-------
Implement `insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]`.
`intervals` is sorted by start and its intervals are pairwise disjoint. Insert
`new_interval`, merging it with every interval it overlaps, and return the result, still
sorted and disjoint.

Intervals are CLOSED ([1, 2] and [2, 3] overlap at the point 2 and merge; [1, 2] and
[3, 4] do not). Do NOT modify the inputs; build new lists for the output.

Examples
--------
    insert([[1, 3], [6, 9]], [2, 5])                            ->  [[1, 5], [6, 9]]
    insert([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]) ->  [[1, 2], [3, 10], [12, 16]]
    insert([], [5, 7])                                          ->  [[5, 7]]
    insert([[1, 5]], [2, 3])                                    ->  [[1, 5]]

Constraints
-----------
0 <= len(intervals) <= 10^5; all endpoints fit in 32 bits; start <= end everywhere.

Aim for
-------
O(n) time: no sorting (the input is already sorted).
"""

from __future__ import annotations


def insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
