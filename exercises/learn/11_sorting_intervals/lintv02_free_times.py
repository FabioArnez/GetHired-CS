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


def free_times(bookings: list[list[int]], opens: int, closes: int) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
