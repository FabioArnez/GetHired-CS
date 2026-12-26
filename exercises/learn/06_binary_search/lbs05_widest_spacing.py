"""lbs05 · Market Stalls Far Apart  (easy · 10 min)

Lesson: Binary search on the answer (learn/06_binary_search)
Kind: complete the missing lines. The search loop and the outline of the check are given.

Problem
-------
A street has free spots at the positions in `spots` (different integers, sorted from small to large). You must
put up `k` market stalls, each on a spot of its own, with 2 <= k <= len(spots). Choose the spots so that the
two stalls that are closest to each other are as far apart as possible, and return that distance.

In other words: return the largest `gap` such that k stalls can be placed with every two neighbouring stalls at
least `gap` apart.

This is the search turned round, "the largest value that still works". A small gap is easy to keep and a
large one is hard, so the check answers yes, ..., yes, no, ..., no as the gap grows.

Examples
--------
    widest_spacing([1, 2, 4, 8, 9], 3)   ->  3     (stalls at 1, 4 and 8, or at 1, 4 and 9)
    widest_spacing([1, 2, 4, 8, 9], 2)   ->  8     (the two ends)
    widest_spacing([1, 2, 4, 8, 9], 5)   ->  1     (every spot is used)
    widest_spacing([10, 20], 2)          ->  10

Aim for
-------
O(n log R) time, where n is the number of spots and R is the distance between the first and the last spot.
"""

from __future__ import annotations


def widest_spacing(spots: list[int], k: int) -> int:
    def can_place(gap: int) -> bool:
        # 2. feasible: can k stalls stand so that every two neighbours are at least `gap` apart?
        placed = 1  # the first stall goes on the first spot
        last = spots[0]  # the position of the stall placed most recently
        for s in spots[1:]:
            # Put a stall on spot `s` if it is far enough from the last stall.
            # TODO: your code here
            raise NotImplementedError
        return placed >= k

    # 1. The candidate is the gap. Gap 1 always works, because the spots are different integers. The gap
    #    `hi` below is longer than the whole street, so it surely fails.
    lo, hi = 1, spots[-1] - spots[0] + 1
    # 3. A smaller gap is never harder to keep: can_place answers yes, ..., yes, no, ..., no.
    # 4. Search for the first gap that can NOT be kept, with the boundary loop.
    while lo < hi:
        mid = (lo + hi) // 2
        # Throw away a half, using `can_place(mid)`.
        # TODO: your code here
        raise NotImplementedError
    # 5. lo == hi is the first gap that fails. Return the largest gap that works.
    # TODO: your code here
    raise NotImplementedError
