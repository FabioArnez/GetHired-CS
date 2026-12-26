"""lintv02 · Free Times in a Working Day  (easy · 15 min)

Lesson: Intervals: sort by start, then one sweep (learn/11_sorting_intervals)
Kind: write it yourself.

Problem
-------
A workshop is open from `opens` to `closes`. `bookings` is a list of intervals `[start, end]` with
`opens <= start < end <= closes`, in no particular order. Bookings may overlap, and one may lie inside another.

Return the free times of the day: every stretch `[begin, finish]` with `begin < finish` during which the
workshop is open and no booking is running, in order of time. Each stretch must be as long as possible, so two
stretches never touch or overlap.

A booking is over at its end, so the time from that moment on is free unless another booking is running.
Bookings that only touch, such as `[8, 10]` and `[10, 13]`, leave no free time between them.

Do not change `bookings`.

Examples
--------
    free_times([[10, 12], [9, 11], [15, 16]], 8, 18)    ->  [[8, 9], [12, 15], [16, 18]]
    free_times([[9, 17], [10, 11], [12, 13]], 8, 18)    ->  [[8, 9], [17, 18]]     (two bookings lie inside the long one)
    free_times([[8, 10], [10, 13]], 8, 13)              ->  []                     (the day is full)
    free_times([[12, 14]], 8, 14)                       ->  [[8, 12]]
    free_times([], 8, 18)                               ->  [[8, 18]]

Constraints
-----------
0 <= len(bookings) <= 10^5. Times are integers with 0 <= opens < closes <= 10^12.

Aim for
-------
O(n log n) time: sort once, then one pass. The time must not depend on how long the day is.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Sort the bookings by start and sweep. A free time shows up as a gap: a booking that starts after "
    "everything before it has ended.",
    "Carry one number, `far`: the moment up to which the day is accounted for. Before the first booking that "
    "is `opens`, so the time before the first booking needs no special case.",
    "For each booking: if `start > far`, the stretch `[far, start]` is free. Then, gap or no gap, "
    "`far = max(far, end)`.",
    "After the loop, the day may go on after the last booking has ended: if `far < closes`, the stretch "
    "`[far, closes]` is free as well.",
]
# <<< HIDE


def free_times(bookings: list[list[int]], opens: int, closes: int) -> list[list[int]]:
    # >>> SOLUTION
    free: list[list[int]] = []
    far = opens  # the furthest end so far: the day is accounted for up to this moment
    for start, end in sorted(bookings):  # sorted() builds a new list, so the caller's list is untouched
        if start > far:  # a gap between everything so far and this booking
            free.append([far, start])
        far = max(far, end)  # never `far = end`: this booking may lie inside an earlier, longer one
    if far < closes:  # the time after the last booking has ended
        free.append([far, closes])
    return free
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) time for the sort, O(n) extra space for the sorted copy and the answer.
# The twist: the lesson's sweep carried the start of the group and its furthest end, because it measured the
#   groups. A gap lies between two groups, so its two ends are the furthest end so far and the start of the
#   booking that comes after the gap. One carried number is enough, and nothing needs to be "closed".
# Starting with `far = opens` removes two special cases: the free time before the first booking is found by
#   the same test as every other gap, and an empty list of bookings falls through to the last `if`.
# Bugs to know by sight:
#   - `far = end`: after [9, 17] and [10, 11] the day would seem accounted for only up to 11, and [12, 13]
#     would report the false gap [11, 12].
#   - `start >= far`: touching bookings would produce an empty "free time" such as [10, 10].
#   - forgetting the stretch after the last booking.
# Follow-up an interviewer may ask: what if bookings may stick out of the opening hours? Clip each one first
#   (`max(start, opens)`, `min(end, closes)`) and drop those that end up empty.
# <<< HIDE
