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

# >>> HIDE
HINTS = [
    "Re-sorting on every find_median is O(n log n) per query. You only ever need the one or two "
    "values in the middle: what structure gives quick access to 'the largest of the small half' "
    "and 'the smallest of the large half'?",
    "Keep two heaps: `low`, a max-heap ({{store -x :: priority_queue<int> :: BinaryHeap<i32>}}) with "
    "the smaller half, and `high`, a min-heap {{with :: (with greater<>) with :: (of Reverse<i32>) "
    "with}} the larger half. Invariants: every value in low <= every value in high, and len(low) == "
    "len(high) or len(low) == len(high) + 1.",
    "add_num: push x into low, then move low's max into high (this keeps the ordering invariant); if "
    "high is now bigger than low, move high's min back. find_median: {{-low[0] if the sizes differ, "
    "else (-low[0] + high[0]) / 2 :: the top of low if the sizes differ, else the mean of both tops "
    "(divide by 2.0, not by 2)}}.",
]
# <<< HIDE


class MedianFinder:
    def __init__(self) -> None:
        # >>> SOLUTION
        self.low: list[int] = []  # max-heap via negation: the smaller half
        self.high: list[int] = []  # min-heap: the larger half
        # === STUB
        # # TODO: set up the state you need
        # pass
        # <<< SOLUTION

    def add_num(self, x: int) -> None:
        # >>> SOLUTION
        # Route x through `low` so that the largest of (low + x) ends up in `high`: whatever x
        # is, every value in low stays <= every value in high.
        heapq.heappush(self.high, -heapq.heappushpop(self.low, -x))
        # Restore the size invariant: low has the same size as high, or one more.
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))
        # <<< SOLUTION

    def find_median(self) -> float:
        # >>> SOLUTION
        if len(self.low) > len(self.high):  # odd count: the extra element is the median
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: add_num O(log n) (at most three heap operations), find_median O(1); O(n) space.
#
# Pitfalls:
#   * Forgetting the negation on the way in OR out of the max-heap (the most common bug).
#   * Balancing sizes but not ORDER: pushing x straight into the smaller heap can put a big
#     value in `low`. Routing through the other heap (push, then move the top across) fixes both.
#   * State at class level (`low = []` in the class body) is shared by every instance.
#   * Integer vs float: (a + b) / 2 is a float in Python 3; // would truncate 1.5 to 1.
#
# Alternatives to mention:
#   * A sorted list with bisect.insort: O(log n) search but O(n) insertion (memmove); fast in
#     practice for small n, and the "SortedList" (sortedcontainers) answer in real code.
#   * An order-statistic tree / skip list: O(log n) insert and O(log n) select.
#
# Follow-ups interviewers like:
#   * All values are in [0, 100]? A count array of size 101 and a walk to the middle: O(100).
#     99% in [0, 100]? The same, plus two counters for "below" and "above".
#   * Sliding-window median (LeetCode 480)? Two heaps with LAZY deletion (a dict of values to
#     remove, cleaned up when they reach a heap top), or a sorted list with bisect.
#   * Any quantile, not just the median? Keep the heaps at sizes q*n and (1-q)*n. For huge
#     streams use a sketch (t-digest, KLL, P^2) with bounded memory and approximate answers.
# Related: alg47 (single size-k heap), alg52 (heap of end times), alg59 (heap as a priority queue).
# <<< HIDE
