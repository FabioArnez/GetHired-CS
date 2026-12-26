"""py06 · Binary Search with bisect  (easy · 10 min)

Skills: bisect.bisect_left / bisect_right, half-open intervals, breakpoint tables   Similar: LeetCode 34
Why it matters: hand-written binary search is where off-by-one bugs live. Knowing exactly
what bisect_left and bisect_right return lets you answer range-count, floor/ceil and
"which bucket?" questions in one line, and is the model for every custom binary search
(the 05_binary_search group).

Problem
-------
  * grade(score: float) -> str
      'F' below 60, 'D' for [60, 70), 'C' for [70, 80), 'B' for [80, 90), 'A' for 90 and above.
      Use a sorted list of breakpoints and bisect, not an if/elif chain.
  * count_in_range(sorted_nums: list[int], lo: int, hi: int) -> int
      How many values v satisfy lo <= v <= hi (0 when lo > hi).
  * floor_value(sorted_nums: list[int], x: int) -> int | None
      The largest value <= x, or None if there is none.
  * ceil_value(sorted_nums: list[int], x: int) -> int | None
      The smallest value >= x, or None if there is none.

sorted_nums is sorted ascending and may contain duplicates. Do not modify it.

Examples
--------
    grade(59.5) -> 'F'    grade(60) -> 'D'    grade(89.99) -> 'B'    grade(100) -> 'A'
    count_in_range([1, 2, 2, 2, 5, 7], 2, 5)   ->  4
    count_in_range([1, 2, 2, 2, 5, 7], 3, 4)   ->  0
    floor_value([1, 3, 3, 8], 5)  ->  3        floor_value([1, 3, 3, 8], 0)  ->  None
    ceil_value([1, 3, 3, 8], 5)   ->  8        ceil_value([1, 3, 3, 8], 9)   ->  None

Constraints
-----------
0 <= len(sorted_nums) <= 10^6; many queries per list.

Aim for
-------
O(log n) per call. For each call, say which of bisect_left / bisect_right you need and why.
"""

from __future__ import annotations

import bisect


def grade(score: float) -> str:
    # TODO: your code here
    raise NotImplementedError


def count_in_range(sorted_nums: list[int], lo: int, hi: int) -> int:
    # TODO: your code here
    raise NotImplementedError


def floor_value(sorted_nums: list[int], x: int) -> int | None:
    # TODO: your code here
    raise NotImplementedError


def ceil_value(sorted_nums: list[int], x: int) -> int | None:
    # TODO: your code here
    raise NotImplementedError
