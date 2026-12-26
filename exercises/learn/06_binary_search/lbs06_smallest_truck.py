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


def smallest_truck(weights: list[int], days: int) -> int:
    # TODO: your code here
    raise NotImplementedError
