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

# >>> HIDE
HINTS = [
    "The check: walk along the spots and put a stall on the first spot. When is the next spot far enough to "
    "take another stall? Taking a spot as early as possible never hurts, because it leaves the most room for "
    "the stalls that follow.",
    "In `can_place`: `if s - last >= gap:` then count one more stall (`placed += 1`) and remember where it "
    "stands (`last = s`).",
    "The search looks for the first gap that can NOT be kept. If `can_place(mid)` is True, mid still works, "
    "and so does every smaller gap: the first failure is to the right, `lo = mid + 1`. Otherwise `hi = mid`.",
    "At the end lo is the first gap that fails. The largest gap that works is the one before it: "
    "`return lo - 1`.",
]
# <<< HIDE


def widest_spacing(spots: list[int], k: int) -> int:
    def can_place(gap: int) -> bool:
        # 2. feasible: can k stalls stand so that every two neighbours are at least `gap` apart?
        placed = 1  # the first stall goes on the first spot
        last = spots[0]  # the position of the stall placed most recently
        for s in spots[1:]:
            # Put a stall on spot `s` if it is far enough from the last stall.
            # >>> SOLUTION
            if s - last >= gap:
                placed += 1
                last = s
            # <<< SOLUTION
        return placed >= k

    # 1. The candidate is the gap. Gap 1 always works, because the spots are different integers. The gap
    #    `hi` below is longer than the whole street, so it surely fails.
    lo, hi = 1, spots[-1] - spots[0] + 1
    # 3. A smaller gap is never harder to keep: can_place answers yes, ..., yes, no, ..., no.
    # 4. Search for the first gap that can NOT be kept, with the boundary loop.
    while lo < hi:
        mid = (lo + hi) // 2
        # Throw away a half, using `can_place(mid)`.
        # >>> SOLUTION
        if can_place(mid):
            lo = mid + 1  # mid works, and so does every smaller gap: the first failure is to the right
        else:
            hi = mid  # mid fails: it could be the first failure, so keep it
        # <<< SOLUTION
    # 5. lo == hi is the first gap that fails. Return the largest gap that works.
    # >>> SOLUTION
    return lo - 1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: each call of can_place is one pass, O(n). The search makes about log2(R) calls, where R is the
#   distance between the first and the last spot: O(n log R) time. A street 1 000 000 000 long needs about 30
#   passes.
# The steps of the lesson on this problem:
#   1. candidate: the gap, from 1 to the length of the street
#   2. feasible: place the stalls greedily, each on the first spot that is far enough from the last one
#   3. one switch: a gap that works still works when you make it smaller
#   4. the search is turned round: the answers run yes, ..., no, so look for the first NO
#   5. and return the value before it
# Why the greedy check is right: if any placement with this gap exists, moving its first stall to the first
#   spot and every later stall to the earliest spot that is far enough never breaks it.
# The other way to turn the search round keeps "the largest gap that works" in lo:
#   `lo, hi = 1, street`, `mid = (lo + hi + 1) // 2`, `if can_place(mid): lo = mid` / `else: hi = mid - 1`.
#   The `+ 1` is needed: with lo = mid and a mid that is rounded down, a range of two gaps never shrinks.
# Classic bugs: returning lo (the first gap that fails); `s - last > gap` (a distance equal to the gap is
#   enough); measuring from the previous spot and not from the last stall.
# <<< HIDE
