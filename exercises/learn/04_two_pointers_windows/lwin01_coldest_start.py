"""lwin01 · Where the Coldest Stretch Starts  (easy · 8 min)

Lesson: A window of fixed size: update, do not recompute (learn/04_two_pointers_windows)
Kind: complete the missing lines. The first window and the loop are given.

Problem
-------
`temps[i]` is the temperature of day `i`, and `1 <= k <= len(temps)`. The coldest stretch is the run of `k`
days in a row whose temperatures have the smallest sum. Return the position of its first day.

If several stretches share the smallest sum, return the start of the earliest one. Temperatures may be below
zero.

Examples
--------
    coldest_start([5, 1, 2, 6, 1, 1], 2)   ->  4     (1 + 1 = 2, on days 4 and 5)
    coldest_start([3, 1, 2, 1, 2], 2)      ->  1     (the sum 3 occurs three times; the earliest starts at day 1)
    coldest_start([2, -3, 4, -3], 1)       ->  1
    coldest_start([4, 7], 2)               ->  0     (there is only one stretch)

Aim for
-------
O(n) time and O(1) extra space: one addition and one subtraction for each window, and no `sum` inside the loop.
"""

from __future__ import annotations


def coldest_start(temps: list[int], k: int) -> int:
    total = sum(temps[:k])  # 1. build the first window: days 0 to k - 1
    best_total = total  # 3. record: the first window is the best so far, and it starts at day 0
    best_start = 0
    for i in range(k, len(temps)):  # 2. slide: day i enters
        # add the entering item and take off the leaving item
        # TODO: your code here
        raise NotImplementedError
        # 3. record: if this window is colder than the best so far, remember its total and where it starts
        # TODO: your code here
        raise NotImplementedError
    return best_start
