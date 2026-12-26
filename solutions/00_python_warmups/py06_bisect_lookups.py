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

# >>> HIDE
HINTS = [
    "bisect_left(a, x): number of elements < x. bisect_right(a, x): number of elements <= x. "
    "Both are also 'the index where x would be inserted'.",
    "grade: 'FDCBA'[bisect_right([60, 70, 80, 90], score)] (a score of exactly 60 must land in 'D').",
    "count_in_range = (#elements <= hi) - (#elements < lo). floor: the element just before "
    "bisect_right(a, x); ceil: the element at bisect_left(a, x). Check the index is in range.",
]
# <<< HIDE


def grade(score: float) -> str:
    # >>> SOLUTION
    breakpoints = [60, 70, 80, 90]
    # bisect_right counts breakpoints <= score, so a score equal to a breakpoint moves up a grade.
    return "FDCBA"[bisect.bisect_right(breakpoints, score)]
    # <<< SOLUTION


def count_in_range(sorted_nums: list[int], lo: int, hi: int) -> int:
    # >>> SOLUTION
    if lo > hi:
        return 0
    # (#values <= hi) - (#values < lo)
    return bisect.bisect_right(sorted_nums, hi) - bisect.bisect_left(sorted_nums, lo)
    # <<< SOLUTION


def floor_value(sorted_nums: list[int], x: int) -> int | None:
    # >>> SOLUTION
    i = bisect.bisect_right(sorted_nums, x)  # sorted_nums[:i] are exactly the values <= x
    return sorted_nums[i - 1] if i > 0 else None
    # <<< SOLUTION


def ceil_value(sorted_nums: list[int], x: int) -> int | None:
    # >>> SOLUTION
    i = bisect.bisect_left(sorted_nums, x)  # sorted_nums[i:] are exactly the values >= x
    return sorted_nums[i] if i < len(sorted_nums) else None
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The one fact to memorize: for sorted a,
#     bisect_left(a, x)  == number of elements <  x  (first index with a[i] >= x)
#     bisect_right(a, x) == number of elements <= x  (first index with a[i] >  x)
#   Everything else follows. For a missing x the two are equal; for present x they bracket
#   the run of copies: a[bisect_left:bisect_right] == [x, x, ..., x].
# Complexity: O(log n) per query. insort (insert keeping order) is O(n) because of the list
#   shift; for many inserts plus order queries, use a heap or sortedcontainers.SortedList.
# Pitfalls:
#   * Using bisect_left in grade() puts a score of exactly 60 into 'F'.
#   * Forgetting the i > 0 / i < len checks: a[-1] silently returns the LAST element.
#   * Floats: breakpoints like 0.1 * 3 are not exact; keep breakpoints as the literal values.
# key= (Python 3.10+): bisect.bisect_left(records, 7, key=lambda r: r.time) searches a list
#   sorted by that key without building a separate list of keys.
# Follow-ups:
#   * First and last position of x (LeetCode 34): bisect_left and bisect_right - 1.
#   * Binary search "on the answer" (smallest capacity that works...): same idea on a
#     monotone predicate instead of an array; see the 05_binary_search group.
#   * Ranged counts with updates: a Fenwick tree (binary indexed tree), O(log n) both.
# <<< HIDE
