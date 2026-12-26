"""lrun06 · Longest Climb  (easy · 15 min)

Lesson: Calls, loops and tracing by hand (learn/00_how_python_runs)
Kind: write it yourself.

Problem
-------
A climb is a stretch of neighbouring positions in which every value is strictly larger than the value just
before it. A single value on its own is a climb of length 1.

Return the length of the longest climb in `nums`. Return 0 for an empty list.

Examples
--------
    longest_climb([3, 4, 9, 2, 5])      ->  3     (3, 4, 9)
    longest_climb([5, 5, 5])            ->  1     (equal values do not climb)
    longest_climb([9, 7, 1, 2, 3, 4])   ->  4     (1, 2, 3, 4: a climb may end at the last position)
    longest_climb([6])                  ->  1
    longest_climb([])                   ->  0

Constraints
-----------
0 <= len(nums) <= 1000. Values are integers and may be negative.

Aim for
-------
One loop. Before you run the tests, trace your function by hand on [1, 2, 3] and on [5, 1], with one column
for every name that changes.

Similar: LeetCode 674
"""

from __future__ import annotations


def longest_climb(nums: list[int]) -> int:
    # TODO: your code here
    raise NotImplementedError
