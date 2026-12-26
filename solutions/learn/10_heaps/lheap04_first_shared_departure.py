"""lheap04 · The First Shared Departure  (easy · 18 min)

Lesson: Heap techniques: the best k, and the next of many (learn/10_heaps)
Kind: write it yourself.

Problem
-------
Several bus lines stop at one square. `timetables[line]` holds the departure minutes of one line in strictly
increasing order, so no line leaves twice in the same minute. Return the earliest minute at which at least two
lines leave together, or `None` if that never happens.

The timetables can be very long, and a shared minute usually comes early. So take the departures in order of
time, one after another, and stop at the first minute that comes twice. Do not read the timetables to their
ends first, and do not pour them into one list or one set.

A timetable is a list or a `range`. Use only `len(times)` and `times[position]` on it: both work on a list and
on a `range` in one step. Write the heap yourself, with `heappush` and `heappop`.

Examples
--------
    first_shared_departure([[3, 10, 12], [5, 10, 20], [8, 12]])     ->  10    (12 is shared too, but later)
    first_shared_departure([[1, 4], [2, 5], [3, 6]])                ->  None
    first_shared_departure([[7], [7]])                              ->  7
    first_shared_departure([[2, 9], [], [9]])                       ->  9     (a line may have no departures)
    first_shared_departure([range(4, 1000, 6), range(7, 1000, 9)])  ->  16    (4, 10, 16, ... and 7, 16, ...)
    first_shared_departure([])                                      ->  None

Constraints
-----------
0 <= number of lines <= 1000. Minutes are integers. A timetable may hold up to 10^9 minutes (as a `range`).

Aim for
-------
With k lines, O(log k) per departure handed over, and nothing read beyond the answer. The heap never holds
more than k entries.
"""

from __future__ import annotations

from collections.abc import Sequence

# >>> HIDE
import heapq

HINTS = [
    "The next departure overall is always the next departure of one of the lines: one of the fronts. Keep one "
    "entry per line in a heap, with the minute first.",
    "An entry must say where it came from, so that the next one of the same line can follow: "
    "`(minute, line, position)`. Start with `(times[0], line, 0)` for every line that has a departure.",
    "Pop the smallest entry. Then push `(timetables[line][position + 1], line, position + 1)`, but only if "
    "`position + 1 < len(timetables[line])`.",
    "The minutes come out of the heap in rising order, so two lines that leave together come out one straight "
    "after the other. Remember the minute you popped last, and return the new minute if it is the same.",
]
# <<< HIDE


def first_shared_departure(timetables: Sequence[Sequence[int]]) -> int | None:
    # >>> SOLUTION
    heap: list[tuple[int, int, int]] = []  # one entry per line: (minute, line, position in that timetable)
    for line, times in enumerate(timetables):
        if len(times) > 0:
            heapq.heappush(heap, (times[0], line, 0))  # 1. the front of every source
    last = None  # the minute that was handed over last
    while heap:
        minute, line, position = heapq.heappop(heap)  # 2. hand over the smallest front
        if minute == last:
            return minute  # the same minute twice in a row: two different lines, because a line never repeats
        last = minute
        if position + 1 < len(timetables[line]):
            # 3. push the next item of the same source
            heapq.heappush(heap, (timetables[line][position + 1], line, position + 1))
    return None
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: with k lines the heap holds at most k entries, so every departure handed over costs O(log k).
#   If the answer is the m-th departure overall, the work is O((k + m) log k), however long the timetables are.
#   Extra space: O(k).
# The twist compared with the lesson's example: nothing is collected. The loop only compares each minute with
#   the one handed over before it, and that is enough because the heap hands the minutes over in rising order:
#   equal minutes are neighbours in that order.
# Why two equal minutes in a row must come from two lines: a timetable is strictly increasing, so one line
#   never delivers the same minute twice.
# Ties inside the heap: two entries with the same minute are compared on their second element, the line
#   number, which is different for every entry. So the position is never needed to settle a tie, and nothing
#   that cannot be compared is ever looked at.
# Why not a set or a dict of all the minutes: it finds the answer too, in O(N) for N departures in total, but
#   it has to read everything first. With timetables of a year, or with a feed that never ends, that is too
#   much. The heap reads only as far as the answer.
# Why not sort everything: the same objection, and it throws away the order that each timetable already has.
# `heapq.merge(*timetables)` hands the minutes over in this same order, one at a time, with this same heap
#   inside. Once you can write the loop yourself, use it.
# Follow-up an interviewer may ask: "the first minute at which ALL lines leave together?" Count how many
#   times in a row the same minute comes out, and return when the count reaches k.
# <<< HIDE
