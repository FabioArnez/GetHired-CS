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

# >>> HIDE
HINTS = [
    "Keep the values of the current window in a deque, plus their running total.",
    "MovingAverage.next: append val and add it to the total; if the window is now too long, "
    "popleft() the oldest value and subtract it. Return total / len(window).",
    "RecentCounter.ping: append t, then popleft() while the oldest time is < t - 3000. "
    "The answer is len(queue).",
]
# <<< HIDE


class MovingAverage:
    def __init__(self, size: int):
        # >>> SOLUTION
        self.size = size
        self.window: deque[float] = deque()
        self.total = 0.0  # sum of the values currently in the window
        # <<< SOLUTION

    def next(self, val: float) -> float:
        # >>> SOLUTION
        self.window.append(val)
        self.total += val
        if len(self.window) > self.size:
            self.total -= self.window.popleft()  # O(1), unlike list.pop(0)
        return self.total / len(self.window)
        # <<< SOLUTION


class RecentCounter:
    def __init__(self):
        # >>> SOLUTION
        self.times: deque[int] = deque()  # ping times in the current window, oldest first
        # <<< SOLUTION

    def ping(self, t: int) -> int:
        # >>> SOLUTION
        self.times.append(t)
        # Times are increasing, so every expired ping is at the front. Each ping is appended
        # once and popped at most once: O(1) amortised per call.
        while self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(1) per next(); O(1) amortised per ping() (a single call can pop many items,
#   but the total number of pops over all calls is at most the number of pings).
# deque cheat sheet: append / appendleft / pop / popleft are O(1); d[0] and d[-1] are O(1);
#   d[i] in the middle is O(n); deque(maxlen=k) drops from the other end automatically.
# With deque(maxlen=size) you must read the value about to be evicted BEFORE appending:
#       if len(w) == w.maxlen: total -= w[0]
#       w.append(val); total += val
# Floating point: a running float total accumulates rounding error over millions of updates.
#   Remedies: recompute the sum every N steps, use math.fsum occasionally, or keep integer
#   totals when the inputs are integers. Worth mentioning; interviewers like it.
# Pitfall: sum(self.window) / len(self.window) is correct but O(size) per call (O(n * size)
#   overall); with size = 10^4 and 10^5 calls that is 10^9 additions.
# Alternatives for RecentCounter: bisect on a growing sorted list (O(log n) per call, but
#   memory grows forever); a ring buffer of per-millisecond counts if many pings share t.
# Follow-ups: exponential moving average (no window at all: m = beta * m + (1 - beta) * x,
#   as in Adam and BatchNorm running stats); moving median (two heaps with lazy deletion);
#   sliding-window maximum (monotonic deque; 03_sliding_window group); a rate limiter that
#   rejects a request when the count would exceed a limit.
# <<< HIDE
