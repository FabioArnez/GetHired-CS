"""lintv01 · The Longest Busy Stretch  (easy · 8 min)

Lesson: Intervals: sort by start, then one sweep (learn/11_sorting_intervals)
Kind: complete the missing lines. The sort and the loop are given.

Problem
-------
`bookings` is a list of intervals `[start, end]` with `start < end`, in no particular order. They are the
bookings of one workshop, and they may overlap. A busy stretch is a stretch of time during which the workshop
is in use without a break. Return the length of the longest busy stretch, or 0 if there are no bookings.

A booking that starts exactly when the stretch so far ends leaves no break: `[1, 4]` and `[4, 6]` make one
stretch of length 5.

Examples
--------
    longest_busy_stretch([[8, 11], [1, 4], [3, 9], [5, 6], [13, 15]])  ->  10    (from 1 to 11)
    longest_busy_stretch([[1, 4], [4, 6], [9, 10]])                    ->  5     (from 1 to 6)
    longest_busy_stretch([[1, 10], [2, 3], [4, 6]])                    ->  9     (two bookings lie inside the long one)
    longest_busy_stretch([[5, 7]])                                     ->  2
    longest_busy_stretch([])                                           ->  0

Aim for
-------
O(n log n) time for the sort, then one pass that carries two numbers. Do not change `bookings`.
"""

from __future__ import annotations


def longest_busy_stretch(bookings: list[list[int]]) -> int:
    if not bookings:
        return 0
    xs = sorted(bookings)  # 1. sort by start
    first, far = xs[0]  # 2. open a group: where it starts, and its furthest end so far
    best = 0
    for start, end in xs[1:]:
        # 3. gap or no gap? A gap finishes the group: let its length compete for `best`, then open a new
        #    group with this booking. Without a gap, extend the group.
        # TODO: your code here
        raise NotImplementedError
    # 4. close the last group: return the best length, this group included.
    # TODO: your code here
    raise NotImplementedError
