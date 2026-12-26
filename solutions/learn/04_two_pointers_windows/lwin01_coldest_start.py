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

# >>> HIDE
HINTS = [
    "When day i enters the window, exactly one day leaves it. Which position is k places before i?",
    "The slide is `total += temps[i] - temps[i - k]`: add the entering day, take off the leaving day.",
    "The window that ends at day i holds the k days i - k + 1, ..., i. So it STARTS at i - k + 1, and that is "
    "the number to remember when its total beats the best.",
    "Record with a strict `<`: `if total < best_total:`. With `<=` a later stretch would replace an earlier one "
    "that has the same sum.",
]
# <<< HIDE


def coldest_start(temps: list[int], k: int) -> int:
    total = sum(temps[:k])  # 1. build the first window: days 0 to k - 1
    best_total = total  # 3. record: the first window is the best so far, and it starts at day 0
    best_start = 0
    for i in range(k, len(temps)):  # 2. slide: day i enters
        # add the entering item and take off the leaving item
        # >>> SOLUTION
        total += temps[i] - temps[i - k]
        # <<< SOLUTION
        # 3. record: if this window is colder than the best so far, remember its total and where it starts
        # >>> SOLUTION
        if total < best_total:
            best_total = total
            best_start = i - k + 1
        # <<< SOLUTION
    return best_start


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (k additions for the first window, then two steps per slide), O(1) extra space.
#   Adding every stretch up again, `sum(temps[s:s + k])` for each start s, is O(n * k).
# The twist is the record step. The lesson recorded a sum; here the answer is a position, so two things are
#   remembered together: the best total (to compare with) and the start of the window that had it.
# Index arithmetic: when day i has entered, the window is days i - k + 1 to i. The day that left is i - k,
#   one place before the start. Mixing the two up (best_start = i - k) is the usual off-by-one here.
# Ties: the strict `<` keeps the earliest stretch, because a later stretch with an equal sum does not replace it.
# Negative temperatures need no special care: the update is an addition and a subtraction whatever the signs.
# <<< HIDE
