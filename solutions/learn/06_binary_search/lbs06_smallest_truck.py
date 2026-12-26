"""lbs06 · The Smallest Truck  (medium · 20 min)

Lesson: Binary search on the answer (learn/06_binary_search)
Kind: write it yourself.

Problem
-------
Parcels wait in a queue. `weights[i]` is the weight of parcel i, and the parcels must leave in the order of the
list. One truck drives once a day. Each day it is loaded from the front of the queue, parcel after parcel, as
long as the total weight on board does not exceed its capacity. A parcel is never split.

Return the smallest capacity with which all parcels are shipped within `days` days.

Examples
--------
    smallest_truck([3, 5, 2, 6, 4], 3)   ->  8      (days: [3, 5], [2, 6], [4])
    smallest_truck([3, 5, 2, 6, 4], 1)   ->  20     (everything on one day)
    smallest_truck([3, 5, 2, 6, 4], 5)   ->  6      (one parcel a day: the heaviest must fit)
    smallest_truck([3, 5, 2, 6, 4], 9)   ->  6      (more days than parcels do not help)
    smallest_truck([7], 1)               ->  7

Constraints
-----------
1 <= len(weights) <= 10^5, 1 <= weights[i] <= 10^9, days >= 1.

Aim for
-------
O(n log S) time, where S is the sum of the weights, and O(1) extra space. Trying the capacities one by one can
take billions of passes.

Similar: LeetCode 1011
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "You are asked for the smallest number that is enough. Suppose somebody hands you one capacity: can you "
    "tell, with one pass over the parcels, whether it is enough? And if it is, what about a larger truck?",
    "Write `feasible(capacity)`: load greedily, start a new day whenever the next parcel does not fit any "
    "more, count the days, and return `days_used <= days`. A larger truck never needs more days, so the "
    "answers run no, ..., no, yes, ..., yes.",
    "Safe bounds: the truck must at least carry the heaviest parcel, so `lo = max(weights)`. A truck that "
    "carries everything at once is surely enough, so `hi = sum(weights)`.",
    "Run the boundary loop on the capacities: `mid = (lo + hi) // 2`; `if feasible(mid): hi = mid`, "
    "`else: lo = mid + 1`; return lo.",
]
# <<< HIDE


def smallest_truck(weights: list[int], days: int) -> int:
    # >>> SOLUTION
    def feasible(capacity: int) -> bool:
        # One pass: fill each day as far as it goes. Needs capacity >= max(weights), which `lo` guarantees.
        used, load = 1, 0
        for w in weights:
            if load + w > capacity:  # this parcel does not fit any more: it starts the next day
                used += 1
                load = 0
            load += w
        return used <= days

    # The candidates: the truck must carry the heaviest parcel, and carrying everything at once is enough.
    lo, hi = max(weights), sum(weights)
    # A larger truck never needs more days, so feasible runs no, ..., no, yes, ..., yes: find the first yes.
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid  # enough: mid could be the smallest
        else:
            lo = mid + 1  # not enough, and no smaller truck is either
    return lo
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: feasible is one pass, O(n). The search makes about log2(sum - max) calls: O(n log S) time,
#   O(1) space. For 100,000 parcels of up to 10^9 that is about 47 passes.
# The steps of the lesson on this problem:
#   1. candidate: the capacity, from max(weights) to sum(weights)
#   2. feasible: load greedily and count the days
#   3. one switch: whatever fits into a truck fits into a larger one, so a larger truck never needs more days
#   4. the boundary loop on the capacities
#   5. return the boundary: `hi` is known to be enough, so the result always is
# Why `lo = max(weights)` and not 1: with a capacity below the heaviest parcel the greedy pass is wrong. It
#   would start a new day for that parcel and then load it although it does not fit, and it could answer yes.
#   Either start at max(weights) or make feasible return False when a single parcel is too heavy.
# Why greedy loading is right: sending a parcel on an earlier day never forces a later parcel onto a later day.
# Classic bugs: `if load + w >= capacity` (a load equal to the capacity is allowed); starting `used` at 0;
#   forgetting that the parcels must stay in order (sorting them solves a different problem).
# The same search, with another feasible, solves "split a row of books among k readers so that the largest
#   share is as small as possible" and alg29.
# <<< HIDE
