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

# >>> HIDE
HINTS = [
    "Step 3 is one comparison: the start of this booking against `far`, the furthest end of the group so far.",
    "A gap (`start > far`) finishes the group: its length is `far - first`. Let it compete with `best`, then "
    "open a new group with `first, far = start, end`.",
    "No gap: the booking belongs to the group. It may end earlier than the group does, so `far = max(far, end)`.",
    "After the loop one group is still open. Step 4 returns the larger of `best` and `far - first`.",
]
# <<< HIDE


def longest_busy_stretch(bookings: list[list[int]]) -> int:
    if not bookings:
        return 0
    xs = sorted(bookings)  # 1. sort by start
    first, far = xs[0]  # 2. open a group: where it starts, and its furthest end so far
    best = 0
    for start, end in xs[1:]:
        # 3. gap or no gap? A gap finishes the group: let its length compete for `best`, then open a new
        #    group with this booking. Without a gap, extend the group.
        # >>> SOLUTION
        if start > far:
            best = max(best, far - first)
            first, far = start, end
        else:
            far = max(far, end)
        # <<< SOLUTION
    # 4. close the last group: return the best length, this group included.
    # >>> SOLUTION
    return max(best, far - first)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log n) time (the sort), O(n) extra space for the sorted copy. The pass itself carries two
#   numbers, `first` and `far`.
# The twist: the lesson's example added the length of every finished group to a total. Here a finished group
#   competes for a maximum. The sweep is the same; only what happens when a group closes has changed.
# The two classic bugs are both in step 3 and step 4:
#   - `far = end` in place of `far = max(far, end)`: after [1, 10] and [2, 3] the group would seem to end at 3,
#     and [4, 6] would start a new one. The answer for [[1, 10], [2, 3], [4, 6]] would be 2, not 9.
#   - forgetting step 4: the last group never meets a gap, so nothing inside the loop ever measures it.
# `start > far` or `start >= far`? With `>` a booking that starts exactly at `far` continues the stretch, which
#   is what this statement asks for. Always look for that sentence in a statement.
# <<< HIDE
