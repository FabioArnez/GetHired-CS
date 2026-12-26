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
            # TODO: your code here
            raise NotImplementedError
    # 5. the answer: the best choice may end with any booking. Set `last` to the position of the largest cell.
    # TODO: your code here
    raise NotImplementedError
    chosen: list[int] = []
    # Walk back from `last` along `prev` until it says None, and append every position you pass to `chosen`.
    # TODO: your code here
    raise NotImplementedError
    chosen.reverse()  # the walk met the bookings from the last one to the first one
    return chosen
