"""lintv04 · The First Slot Free for Both  (medium · 15 min)

Lesson: Intervals: count what is open, and walk two lists (learn/11_sorting_intervals)
Kind: write it yourself.

Problem
-------
Two people want to meet for `d` minutes. Each of them hands in the times at which they are free: `free_a` and
`free_b` are lists of intervals `[start, end]` in minutes, with `start < end`. Each list is sorted by start, and
inside a list every slot starts after the slot before it has ended, so two slots of one person never overlap
or touch.

Return the earliest meeting of exactly `d` minutes that lies inside a free slot of both, as
`[begin, begin + d]`. Return `None` if there is no such meeting.

A slot `[10, 20]` is free from minute 10 up to minute 20, so a meeting `[10, 20]` fits into it exactly, and the
slots `[10, 20]` and `[20, 30]` have no time in common.

Do not change the two lists.

Examples
--------
    first_common_slot([[10, 50], [60, 120]], [[0, 15], [60, 70]], 8)     ->  [60, 68]   (10 to 15 is too short)
    first_common_slot([[10, 50], [60, 120]], [[0, 15], [60, 70]], 5)     ->  [10, 15]
    first_common_slot([[10, 50], [60, 120]], [[0, 15], [60, 70]], 12)    ->  None
    first_common_slot([[0, 100]], [[0, 3], [10, 14], [50, 70]], 10)      ->  [50, 60]   (one long slot meets three)
    first_common_slot([[10, 20]], [[20, 30]], 1)                         ->  None       (they only touch)
    first_common_slot([], [[0, 30]], 10)                                 ->  None

Constraints
-----------
0 <= len(free_a), len(free_b) <= 10^5. Times are integers from 0 to 10^9, and 1 <= d <= 10^9.

Aim for
-------
O(m + n) time for lists of m and n slots, O(1) extra space, no sorting. Comparing every slot of one person
with every slot of the other is O(m * n).
"""

from __future__ import annotations


def first_common_slot(free_a: list[list[int]], free_b: list[list[int]], d: int) -> list[int] | None:
    # TODO: your code here
    raise NotImplementedError
