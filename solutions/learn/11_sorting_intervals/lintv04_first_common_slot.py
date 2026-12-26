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

# >>> HIDE
HINTS = [
    "Walk the two lists with one position each, and look at the two current slots: one slot of each person.",
    "The time that two slots have in common runs from the later of the two starts to the earlier of the two "
    "ends. If that stretch is at least `d` long, the meeting starts at its beginning.",
    "Otherwise one of the two slots has to go: the one that ends first. Every later slot of the other person "
    "starts after it has ended, so it has nothing more to offer. The other slot may still fit a later one.",
    "`begin = max(a[0], b[0])`, `finish = min(a[1], b[1])`; `if finish - begin >= d: return [begin, begin + d]`; "
    "then move `i` if `a[1] <= b[1]`, otherwise `j`. When a list runs out, return `None`.",
]
# <<< HIDE


def first_common_slot(free_a: list[list[int]], free_b: list[list[int]], d: int) -> list[int] | None:
    # >>> SOLUTION
    i = j = 0  # the current slot of each list
    while i < len(free_a) and j < len(free_b):
        a, b = free_a[i], free_b[j]
        begin = max(a[0], b[0])  # the time both are free begins at the later start
        finish = min(a[1], b[1])  # and is over at the earlier end
        if finish - begin >= d:  # negative when the two slots do not overlap at all
            return [begin, begin + d]
        if a[1] <= b[1]:  # drop the slot that ends first: no later slot of the other list can reach it
            i += 1
        else:
            j += 1
    return None  # one list has run out: no slot is left to pair with
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: every round moves one of the two positions one step, so at most m + n rounds: O(m + n) time,
#   O(1) extra space.
# Why the first hit is the earliest: the walk meets the overlapping pairs of slots in order of time, and inside
#   one common stretch the earliest meeting starts at its beginning.
# The twist: the lesson's walk asked "do the two current intervals overlap?". Here the question is "how long
#   is what they share?", and `finish - begin` answers both: it is negative or zero when they share nothing.
# Why "the one that ends first" and not "both": in the fourth example the slot [0, 100] meets [0, 3], then
#   [10, 14], then [50, 70]. Dropping both after the first look would throw [0, 100] away.
# If the two slots end at the same moment, either may be dropped: the other one is dropped in the next round,
#   because nothing that comes later can share time with it.
# Follow-ups an interviewer may ask: what if the lists are not sorted (sort each first: O(m log m + n log n))?
#   What if there are k people (take the common free time of two lists as a new list and go on, or sweep all
#   start and end events with a running count and look for a stretch where the count is k)?
# <<< HIDE
