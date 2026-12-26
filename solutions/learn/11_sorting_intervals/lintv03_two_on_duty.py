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

# >>> HIDE
HINTS = [
    "Step 1: a shift makes two events, `(start, 1)` and `(end, -1)`: a time and a change of the count.",
    "Between two events nothing changes. So when the walk arrives at an event, `on_duty` is still the count "
    "that held since the event before it, at time `prev`.",
    "Step 4: if `on_duty >= 2`, the stretch from `prev` to `time` counts: `total += time - prev`. Ask this "
    "before the count changes.",
    "Step 5: `on_duty += change`, and `prev = time` so that the next event knows where its stretch began.",
]
# <<< HIDE


def time_with_two(shifts: list[list[int]]) -> int:
    events: list[tuple[int, int]] = []
    for start, end in shifts:
        # 1. two events per shift: (time, change of the count)
        # >>> SOLUTION
        events.append((start, 1))
        events.append((end, -1))
        # <<< SOLUTION
    events.sort()  # 2. sort the events by time
    on_duty = 0  # 3. the running count
    total = 0
    prev = 0  # the time of the event before the current one
    for time, change in events:
        # 4. `on_duty` guards have been on duty since the event before this one. If that is at least two,
        #    the time since then counts.
        # >>> SOLUTION
        if on_duty >= 2:
            total += time - prev
        # <<< SOLUTION
        # 5. now apply this event, and remember its time for the next one.
        # >>> SOLUTION
        on_duty += change
        prev = time
        # <<< SOLUTION
    return total


# >>> HIDE
# Notes
# -----
# Complexity: 2n events, O(n log n) for the sort, O(n) for the walk, O(n) extra space.
# The twist: the lesson's walk asked its question at an event ("is the load over the limit now?"). This one
#   asks about the stretch BETWEEN two events, so it has to remember where the previous event was, and it has
#   to ask before it applies the change: the old count is the one that held during the stretch.
# The order of events at the same time does not matter here. Whatever the count does between two events at
#   time 5, the stretch between them has length 0 and adds nothing. That is special to questions about lengths
#   of time; a question such as "is the count ever above the limit?" depends on that order.
# The sweep of the previous lesson cannot answer this: it knows whether the building is guarded, not by how
#   many. Change 2 to 1 and this walk measures the same thing as that sweep.
# Follow-up: "at least k guards" is the same code with `k` in place of 2.
# <<< HIDE
