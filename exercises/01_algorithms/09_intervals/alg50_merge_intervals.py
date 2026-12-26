"""alg50 · Merge Intervals  (medium · 20 min)

Pattern: sort by start, then sweep and extend the last interval   Similar: LeetCode 56
Why it matters: the entry point of every interval question (calendar slots, time ranges
in logs, merging detected segments in audio or video, non-maximum suppression in 1-D).
It also tests two habits: sort first, and do not mutate the caller's data by accident.

Problem
-------
Implement `merge(intervals: list[list[int]]) -> list[list[int]]`. Each interval
[start, end] (start <= end) is CLOSED: it contains both endpoints, so [1, 4] and [4, 5]
overlap (they share the point 4) and merge into [1, 5], while [1, 2] and [3, 4] do not.
Return the union as a list of disjoint intervals sorted by start. The input can be in any
order and may be empty.

Do NOT modify `intervals` or the inner lists: build new lists for the output.

Examples
--------
    merge([[1, 3], [2, 6], [8, 10], [15, 18]])  ->  [[1, 6], [8, 10], [15, 18]]
    merge([[1, 4], [4, 5]])                     ->  [[1, 5]]
    merge([[4, 7], [1, 4]])                     ->  [[1, 7]]
    merge([])                                   ->  []

Constraints
-----------
0 <= len(intervals) <= 10^5; -10^9 <= start <= end <= 10^9.

Aim for
-------
O(n log n) time (the sort), O(n) for the output.
"""

from __future__ import annotations


def merge(intervals: list[list[int]]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
