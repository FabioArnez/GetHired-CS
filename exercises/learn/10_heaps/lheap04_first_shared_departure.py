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


def first_shared_departure(timetables: Sequence[Sequence[int]]) -> int | None:
    # TODO: your code here
    raise NotImplementedError
