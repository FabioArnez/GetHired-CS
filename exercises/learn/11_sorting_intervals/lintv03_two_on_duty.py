"""lintv03 · At Least Two on Duty  (easy · 8 min)

Lesson: Intervals: count what is open, and walk two lists (learn/11_sorting_intervals)
Kind: complete the missing lines. The two loops are given.

Problem
-------
`shifts` is a list of intervals `[start, end]` with `start < end`: the shifts of the guards of a building, in
no particular order. A guard is on duty from `start` and has left at `end`. Return the total time during which
at least two guards are on duty at once.

Time with three or more guards counts once, like any other time with at least two.

Examples
--------
    time_with_two([[1, 5], [3, 8], [7, 10]])    ->  3     (from 3 to 5 and from 7 to 8)
    time_with_two([[1, 10], [2, 6], [4, 8]])    ->  6     (from 2 to 8; from 4 to 6 there are three)
    time_with_two([[1, 4], [4, 9]])             ->  0     (one leaves at the moment the other arrives)
    time_with_two([[2, 5]])                     ->  0
    time_with_two([])                           ->  0

Aim for
-------
O(n log n) time: two events per shift, one sort, one walk with a running count.
"""

from __future__ import annotations


def time_with_two(shifts: list[list[int]]) -> int:
    events: list[tuple[int, int]] = []
    for start, end in shifts:
        # 1. two events per shift: (time, change of the count)
        # TODO: your code here
        raise NotImplementedError
    events.sort()  # 2. sort the events by time
    on_duty = 0  # 3. the running count
    total = 0
    prev = 0  # the time of the event before the current one
    for time, change in events:
        # 4. `on_duty` guards have been on duty since the event before this one. If that is at least two,
        #    the time since then counts.
        # TODO: your code here
        raise NotImplementedError
        # 5. now apply this event, and remember its time for the next one.
        # TODO: your code here
        raise NotImplementedError
    return total
