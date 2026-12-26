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


class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float, clock: Callable[[], float]) -> None:
        # Suggested state: capacity, rate, clock, current tokens, time of last refill.
        # Remember to read the clock once here for the initial "last refill" time.
        raise NotImplementedError


    def allow(self, cost: float = 1) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def available(self) -> float:
        # TODO: your code here
        raise NotImplementedError


class SlidingWindowLog:
    def __init__(self, limit: int, window: float, clock: Callable[[], float]) -> None:
        # Suggested state: limit, window, clock, and a container of accepted timestamps.
        raise NotImplementedError

    def allow(self) -> bool:
        # TODO: your code here
        raise NotImplementedError


class SlidingWindowCounter:
    def __init__(self, limit: int, window: float, clock: Callable[[], float]) -> None:
        # Suggested state: limit, window, clock, current window index, curr and prev counts.
        raise NotImplementedError

    def allow(self) -> bool:
        # TODO: your code here
        raise NotImplementedError


class KeyedLimiter:
    def __init__(self, factory: Callable[[], object]) -> None:
        # Suggested state: the factory and a dict key -> limiter.
        raise NotImplementedError

    def allow(self, key, *args) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def clients(self) -> int:
        # TODO: your code here
        raise NotImplementedError
