"""ldp05 · The Best-Paid Bookings  (easy · 10 min)

Lesson: Every earlier position: best ending here, and splitting a sequence (learn/14_dynamic_programming)
Kind: complete the missing lines. The table, the base case and the loops are given.

Problem
-------
A hall has received requests. `bookings[i] = (start, end, fee)`: whole hours with `start < end`, and a fee of
at least 1. The list is sorted by `start`. Two bookings fit together only if one of them has ended when the
other starts; ending at 5 and starting at 5 is fine.

Choose bookings so that every two of them fit together and the fees add up to as much as possible. Return the
positions of the chosen bookings in increasing order. If several choices earn the same, return any one of them.
An empty list gives `[]`.

Because the list is sorted by start, a chosen booking only has to fit the chosen booking before it: booking `i`
may follow an earlier booking `j` when `j` ends at or before the start of `i`.

Examples
--------
    best_bookings([(1, 4, 5), (2, 3, 2), (3, 6, 4), (4, 7, 6)])   ->  [0, 3]   fees 5 + 6 = 11
    best_bookings([(0, 9, 7), (1, 2, 3), (2, 5, 3)])              ->  [0]      7 beats 3 + 3
    best_bookings([(1, 2, 1), (2, 3, 1), (3, 4, 1)])              ->  [0, 1, 2]
    best_bookings([])                                             ->  []

Aim for
-------
O(n^2) time and O(n) extra space: one cell for every booking, and every cell looks back at all earlier cells.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "The cell: `best[i]` is the largest total of a choice whose LAST booking is booking i. So an earlier "
    "booking j can come directly before i only if j has ended when i starts: `bookings[j][1] <= start`.",
    "First gap: `if bookings[j][1] <= start and best[j] + fee > best[i]:`, then set `best[i] = best[j] + fee` "
    "and `prev[i] = j`.",
    "Second gap: the best choice may end with any booking, so the answer is at the largest cell: "
    "`last = best.index(max(best))`.",
    "Third gap: `at = last`, then `while at is not None:` append `at` to `chosen` and move on with "
    "`at = prev[at]`.",
]
# <<< HIDE


def best_bookings(bookings: list[tuple[int, int, int]]) -> list[int]:
    n = len(bookings)
    if n == 0:
        return []
    best = [0] * n  # 1. the cell: best[i] is the largest total of a choice whose LAST booking is i
    prev: list[int | None] = [None] * n  # prev[i]: the booking chosen directly before i (None: i is the first)
    for i in range(n):  # 4. the order: left to right
        start, _, fee = bookings[i]
        best[i] = fee  # 3. the base case: booking i on its own
        for j in range(i):  # 2. the recurrence: look back at every earlier booking j
            # May booking i follow booking j, and does that beat what best[i] holds so far?
            # If so, write the better total into best[i] and remember j in prev[i].
            # >>> SOLUTION
            if bookings[j][1] <= start and best[j] + fee > best[i]:
                best[i] = best[j] + fee
                prev[i] = j
            # <<< SOLUTION
    # 5. the answer: the best choice may end with any booking. Set `last` to the position of the largest cell.
    # >>> SOLUTION
    last = best.index(max(best))
    # <<< SOLUTION
    chosen: list[int] = []
    # Walk back from `last` along `prev` until it says None, and append every position you pass to `chosen`.
    # >>> SOLUTION
    at: int | None = last
    while at is not None:
        chosen.append(at)
        at = prev[at]
    # <<< SOLUTION
    chosen.reverse()  # the walk met the bookings from the last one to the first one
    return chosen


# >>> HIDE
# Notes
# -----
# Complexity: O(n^2) time, O(n) space.
# The twist against the tower of the lesson: the rule for "may follow" compares two different fields (the end of
#   the earlier booking with the start of the later one), and the function returns the choice, not its total.
# Why "ending at i": to decide whether a booking may be added you must know when the choice so far ends, and the
#   last booking tells you. "The best total among the first i bookings" would not say when that choice ends.
# Why sorted by start matters: it makes "comes later in the list" and "comes later in time" the same thing, so a
#   choice is a chain in list order and each booking only has to be compared with the one before it.
# prev is set only when best[i] improves, so it always names the cell the stored value came from.
# Follow-up an interviewer may ask: with the bookings also sorted by end, the latest booking that fits before i
#   can be found with bisect, and a running maximum of the cells so far replaces the inner loop: O(n log n).
# <<< HIDE
