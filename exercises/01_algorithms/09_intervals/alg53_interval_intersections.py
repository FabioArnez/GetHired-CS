"""alg53 · Interval List Intersections  (medium · 25 min)

Pattern: two pointers over two sorted interval lists             Similar: LeetCode 986
Why it matters: merging two sorted streams is a pattern you will use for real: aligning
time ranges from two sensors, intersecting availability calendars, joining sorted posting
lists in retrieval. The skill is knowing which pointer to advance, and why.

Problem
-------
Implement `interval_intersection(first: list[list[int]], second: list[list[int]]) -> list[list[int]]`.
Each list holds CLOSED intervals [start, end] (start <= end), sorted by start and pairwise
disjoint within the list. Return the intersection of the two sets of points as a sorted
list of closed intervals. Intervals that only touch still intersect in a single point:
[1, 3] and [3, 5] give [3, 3]. Either list may be empty.

Examples
--------
    interval_intersection([[0, 2], [5, 10], [13, 23], [24, 25]],
                          [[1, 5], [8, 12], [15, 24], [25, 26]])
        ->  [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]
    interval_intersection([[1, 3], [5, 9]], [])    ->  []
    interval_intersection([[1, 7]], [[3, 10]])     ->  [[3, 7]]

Constraints
-----------
0 <= len(first), len(second) <= 10^4; endpoints fit in 32 bits.

Aim for
-------
O(m + n) time, no sorting. Comparing every pair is O(m * n).
"""

from __future__ import annotations


def interval_intersection(first: list[list[int]], second: list[list[int]]) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
