"""alg49 · Median of a Data Stream  (hard · 30 min)

Pattern: two heaps (max-heap of the low half, min-heap of the high half)   Similar: LeetCode 295
Why it matters: the standard "design a data structure with an invariant" question. Online
statistics (running medians and quantiles of losses, latencies or uncertainty scores) are
a real monitoring need, and the two-heap invariant is a clean thing to reason about aloud.

Problem
-------
Implement a class `MedianFinder`:
  * `MedianFinder()` starts with no numbers;
  * `add_num(x: int) -> None` adds an integer to the collection;
  * `find_median() -> float` returns the median of all numbers added so far: the middle
    value for an odd count, the mean of the two middle values for an even count.
find_median is only called after at least one add_num. Calls can be interleaved in any order.

Examples
--------
    mf = MedianFinder()
    mf.add_num(1); mf.add_num(2)
    mf.find_median()  ->  1.5
    mf.add_num(3)
    mf.find_median()  ->  2.0

Constraints
-----------
Up to 10^5 calls in total; values fit in 32 bits.

Aim for
-------
add_num in O(log n), find_median in O(1).
"""

from __future__ import annotations

import heapq


class MedianFinder:
    def __init__(self) -> None:
        # TODO: set up the state you need
        pass

    def add_num(self, x: int) -> None:
        # TODO: your code here
        raise NotImplementedError

    def find_median(self) -> float:
        # TODO: your code here
        raise NotImplementedError
