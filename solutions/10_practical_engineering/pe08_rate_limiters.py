"""pe08 · Rate Limiters: Token Bucket and Sliding Window  (medium · 25 min)

Pattern: class design, lazy time-based state, injected clock       Similar: LeetCode 359, 362
Why it matters: "design a rate limiter" is a staple of practical-engineering and system-design
rounds (reported in Google DeepMind research-engineer loops and CodeSignal-style progressive
assessments; evidence is anecdotal). It is also daily life for anyone calling LLM APIs.
The skill is choosing the algorithm, then handling boundaries and a testable clock cleanly.

Problem
-------
Every class takes a `clock` argument: a zero-argument callable returning the current time in
seconds as a float. Never call `time.time()` yourself; always call `self._clock()`. Tests
script the clock. Times never go backwards. Use only the standard library.

Level 1 - TokenBucket(capacity, refill_rate, clock)
    A bucket holds up to `capacity` tokens and starts FULL. Tokens arrive continuously at
    `refill_rate` tokens per second, never exceeding `capacity`.
    * allow(cost=1) -> bool: if at least `cost` tokens are available, remove them and return
      True. Otherwise return False and change nothing (a denied call consumes nothing).
    * A request with cost > capacity can never succeed: return False.
    * available() -> float: tokens currently in the bucket (after refilling to "now").
    Do not use a background thread: compute the refill lazily from the elapsed time.

Level 2 - SlidingWindowLog(limit, window, clock)
    Allow at most `limit` requests in any window of `window` seconds. allow() -> bool.
    A request accepted at time t counts against the limit for times now with
    t <= now < t + window, and stops counting at exactly t + window. Denied requests are
    not recorded.

Level 3 - SlidingWindowCounter(limit, window, clock)
    A cheap approximation of Level 2 using O(1) memory. Time is cut into fixed windows
    [k*window, (k+1)*window). Keep the accepted count of the current window and of the
    previous one. At time now with frac = (now mod window) / window, the estimate is
        estimate = prev_count * (1 - frac) + curr_count
    allow() -> bool: accept iff estimate + 1 <= limit, and then increment curr_count.
    Denied requests are not counted. If a whole window (or more) passed with no activity, the
    previous count is 0.

Level 4 - KeyedLimiter(factory)
    Per-client limiting. `factory` is a zero-argument callable returning a fresh limiter.
    * allow(key, *args) -> bool: lazily create the limiter for `key` on first use, then
      forward `*args` to that limiter's allow(). Clients are fully independent.
    * clients() -> int: number of distinct keys seen so far.

Examples
--------
    t = [0.0]; clock = lambda: t[0]
    b = TokenBucket(capacity=3, refill_rate=1, clock=clock)
    [b.allow() for _ in range(4)]   ->  [True, True, True, False]     # burst of 3, 4th denied
    t[0] = 2.0;  b.allow(2)         ->  True                          # 2 tokens refilled
    w = SlidingWindowLog(limit=2, window=10, clock=clock)   # at t=2.0
    w.allow(), w.allow(), w.allow() ->  True, True, False
    t[0] = 12.0; w.allow()          ->  True                          # first two expired at 12

Constraints
-----------
capacity, limit >= 1; refill_rate > 0; window > 0; cost >= 1 (may be a float for buckets).
Up to 10^5 calls; each must be O(1) amortised.

Aim for
-------
O(1) amortised per call. Say out loud the trade-offs: token bucket allows bursts and is
O(1) space; the log is exact but O(limit) space; the counter is O(1) space but approximate.
"""

from __future__ import annotations

# >>> HIDE
from collections import deque
from typing import Callable

HINTS = [
    "Token bucket: do not tick a timer. Store (tokens, last_time) and, on each call, add elapsed * refill_rate, capped at capacity.",
    "Refill BEFORE you check the cost, update last_time even when you deny, and only subtract tokens when you accept.",
    "Sliding log: a deque of accepted timestamps. Pop from the left while ts <= now - window, then accept iff len < limit.",
    "Counter: keep (window_index, curr, prev). If the index advanced by 1, prev = curr; by 2 or more, prev = 0; then curr = 0.",
]
# <<< HIDE


class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float, clock: Callable[[], float]) -> None:
        # >>> SOLUTION
        self._capacity = capacity
        self._rate = refill_rate
        self._clock = clock
        self._tokens = float(capacity)  # starts full
        self._last = clock()
        # === STUB
        # # Suggested state: capacity, rate, clock, current tokens, time of last refill.
        # # Remember to read the clock once here for the initial "last refill" time.
        # raise NotImplementedError
        # <<< SOLUTION

    # >>> HIDE
    def _refill(self) -> None:
        now = self._clock()
        elapsed = max(0.0, now - self._last)  # be defensive about a clock that stalls
        self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
        self._last = now

    # <<< HIDE

    def allow(self, cost: float = 1) -> bool:
        # >>> SOLUTION
        self._refill()
        if cost > self._capacity:
            return False  # can never be satisfied, even from a full bucket
        if self._tokens >= cost:
            self._tokens -= cost
            return True
        return False  # denied: consume nothing
        # <<< SOLUTION

    def available(self) -> float:
        # >>> SOLUTION
        self._refill()
        return self._tokens
        # <<< SOLUTION


class SlidingWindowLog:
    def __init__(self, limit: int, window: float, clock: Callable[[], float]) -> None:
        # >>> SOLUTION
        self._limit = limit
        self._window = window
        self._clock = clock
        self._log: deque[float] = deque()  # timestamps of accepted requests, oldest first
        # === STUB
        # # Suggested state: limit, window, clock, and a container of accepted timestamps.
        # raise NotImplementedError
        # <<< SOLUTION

    def allow(self) -> bool:
        # >>> SOLUTION
        now = self._clock()
        while self._log and self._log[0] <= now - self._window:  # expires at exactly t + window
            self._log.popleft()
        if len(self._log) < self._limit:
            self._log.append(now)
            return True
        return False
        # <<< SOLUTION


class SlidingWindowCounter:
    def __init__(self, limit: int, window: float, clock: Callable[[], float]) -> None:
        # >>> SOLUTION
        self._limit = limit
        self._window = window
        self._clock = clock
        self._index: int | None = None  # index of the current fixed window
        self._curr = 0
        self._prev = 0
        # === STUB
        # # Suggested state: limit, window, clock, current window index, curr and prev counts.
        # raise NotImplementedError
        # <<< SOLUTION

    def allow(self) -> bool:
        # >>> SOLUTION
        now = self._clock()
        idx = int(now // self._window)
        if self._index is None:
            self._index = idx
        elif idx != self._index:
            self._prev = self._curr if idx == self._index + 1 else 0
            self._curr = 0
            self._index = idx
        frac = (now - idx * self._window) / self._window
        estimate = self._prev * (1.0 - frac) + self._curr
        if estimate + 1 <= self._limit + 1e-9:  # tiny epsilon: float rounding
            self._curr += 1
            return True
        return False
        # <<< SOLUTION


class KeyedLimiter:
    def __init__(self, factory: Callable[[], object]) -> None:
        # >>> SOLUTION
        self._factory = factory
        self._limiters: dict = {}
        # === STUB
        # # Suggested state: the factory and a dict key -> limiter.
        # raise NotImplementedError
        # <<< SOLUTION

    def allow(self, key, *args) -> bool:
        # >>> SOLUTION
        limiter = self._limiters.get(key)
        if limiter is None:
            limiter = self._limiters[key] = self._factory()
        return limiter.allow(*args)
        # <<< SOLUTION

    def clients(self) -> int:
        # >>> SOLUTION
        return len(self._limiters)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: bucket O(1) time/space; log O(1) amortised time, O(limit) space; counter O(1) both.
# Common bugs:
#   * Forgetting to advance last_time on a denied call (the same elapsed time is then credited twice).
#   * Not capping tokens at capacity after a long idle period (allows an unbounded burst).
#   * Consuming tokens / recording a timestamp for a denied request (punishes clients twice).
#   * Off-by-one at the window edge: decide whether t + window is inside or outside, and be consistent.
#   * Fixed window (reset a counter every window) lets 2*limit through around a boundary; that is
#     the flaw the log and the counter fix.
# Follow-ups interviewers ask:
#   * Which would you use?  Token bucket for burst-tolerant API limits (OpenAI/Anthropic-style
#     requests-per-minute plus a token budget); log when exactness matters; counter for huge key counts.
#   * Memory leak in KeyedLimiter?  Evict idle keys (an LRU or a TTL sweep); a full bucket is
#     equivalent to a fresh one, so it can be dropped safely.
#   * Distributed?  Keep state in Redis and update atomically (a Lua script or INCR + EXPIRE);
#     or shard by client so each limiter has a single owner; or allocate each node a share of the limit.
#   * Clock skew?  Use one time source (the Redis server clock) and a monotonic clock locally; never
#     compare wall clocks of different machines. Wall-clock jumps can grant or deny bursts.
#   * Thread safety?  allow() is a read-modify-write: guard it with a lock per limiter (see pe05).
#   * LLM APIs limit both requests/min and tokens/min: cost=n_tokens fits TokenBucket.allow(cost);
#     clients usually respond to a 429 with exponential backoff and jitter (see pe04).
# <<< HIDE
