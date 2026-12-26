"""py12 · Deques and Streaming Windows  (easy · 10 min)

Skills: collections.deque (append / popleft), running sums, small stateful classes   Similar: LeetCode 346, 933
Why it matters: streaming statistics over a window (moving averages of a loss, rate limiters,
sensor smoothing on a drone) are everyday engineering, and "design a small class with O(1)
updates" is a common interview format. deque is the right queue in Python: list.pop(0) is O(n).

Problem
-------
  * class MovingAverage(size: int)
      next(val: float) -> float adds val to the stream and returns the mean of the last `size`
      values (of all values so far while fewer than `size` have arrived). size >= 1.
  * class RecentCounter()
      ping(t: int) -> int records a request at time t (milliseconds) and returns how many
      recorded requests have a time in [t - 3000, t], this one included. Every call uses a
      strictly larger t than the previous call.

Examples
--------
    ma = MovingAverage(2)
    ma.next(4)  ->  4.0      ma.next(8)  ->  6.0      ma.next(3)  ->  5.5      ma.next(-1)  ->  1.0

    rc = RecentCounter()
    rc.ping(10)    ->  1
    rc.ping(2000)  ->  2
    rc.ping(3010)  ->  3      (window [10, 3010] still contains 10)
    rc.ping(3011)  ->  3      (window [11, 3011]: 10 has expired)
    rc.ping(6500)  ->  1

Constraints
-----------
Up to 10^5 calls; size up to 10^4.

Aim for
-------
O(1) amortised time per call and O(window) memory. Do not re-sum the whole window on every call.
"""

from __future__ import annotations

from collections import deque


class MovingAverage:
    def __init__(self, size: int):
        # TODO: your code here
        raise NotImplementedError

    def next(self, val: float) -> float:
        # TODO: your code here
        raise NotImplementedError


class RecentCounter:
    def __init__(self):
        # TODO: your code here
        raise NotImplementedError

    def ping(self, t: int) -> int:
        # TODO: your code here
        raise NotImplementedError
