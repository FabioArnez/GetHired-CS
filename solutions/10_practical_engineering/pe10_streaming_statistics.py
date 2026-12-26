"""pe10 · Streaming Statistics: Welford, Reservoir Sampling, Running Median  (medium · 30 min)

Pattern: online / one-pass algorithms, numerical stability, heaps        Similar: LeetCode 295, 382
Why it matters: "compute this over a stream that does not fit in memory" is a staple of practical
engineering rounds (progressive CodeSignal-style levels; live-coding for ML infrastructure roles).
For a researcher it is also daily work: running loss/metric statistics, SyncBatchNorm, sampling
a fixed-size subset of logged examples. The trap is `E[x^2] - E[x]^2`, which silently breaks.

Problem
-------
Four levels; pass them in order.

Level 1 - class `RunningStats` (Welford's algorithm, one pass, O(1) memory)
    push(x: float) -> None        add one observation
    count -> int                  (property) number of observations
    mean -> float                 (property) raises ValueError if count == 0
    variance(sample: bool = False) -> float
        population variance (divide by n) by default; sample variance (divide by n - 1) if
        sample=True. Raises ValueError if count == 0, or if sample=True and count < 2.
    std(sample: bool = False) -> float      square root of variance(sample)

    You may NOT store the observations. The tests feed values like 1e9 + noise: the textbook
    formula E[x^2] - E[x]^2 loses every significant digit there, Welford does not.

Level 2 - `RunningStats.merge(other) -> RunningStats`
    Return a NEW RunningStats equal to one that saw both streams (Chan et al. parallel formula).
    Neither operand is modified. Either operand may be empty.

Level 3 - `reservoir_sample(iterable, k, rng) -> list`
    Return k items chosen uniformly at random (without replacement) from `iterable`, in ONE pass,
    O(k) memory, without knowing its length (Algorithm R). If the stream has fewer than k items,
    return all of them. `rng` is a `random.Random`; k == 0 gives []; k < 0 raises ValueError.
    Every k-subset must be equally likely, i.e. each item is included with probability k/n.

Level 4 - class `RunningMedian` (two heaps)
    add(x: float) -> None         O(log n)
    median() -> float             O(1); raises ValueError if empty. For an even count, the mean
                                  of the two middle values.

Examples
--------
    s = RunningStats(); [s.push(v) for v in (2, 4, 4, 4, 5, 5, 7, 9)]
    s.mean  ->  5.0        s.variance()  ->  4.0        s.std()  ->  2.0
    s.variance(sample=True)  ->  4.571428...            (32 / 7)

    m = RunningMedian(); for v in (5, 1, 3): m.add(v)   # median() -> 3
    m.add(10)                                           # median() -> 4.0

Constraints
-----------
Streams up to ~10^5 values. Only the standard library.

Aim for
-------
Level 1-2: O(1) time and memory per value. Level 3: O(k) memory. Level 4: O(log n) per add.
Say out loud why the naive sum-of-squares formula is unstable (catastrophic cancellation).
"""

from __future__ import annotations

# >>> HIDE
import heapq
import math
import random

HINTS = [
    "Level 1: keep count, mean and M2 (the sum of squared deviations from the CURRENT mean). "
    "Never accumulate sum(x**2).",
    "Welford update: n += 1; delta = x - mean; mean += delta / n; M2 += delta * (x - mean) "
    "(note: the SECOND factor uses the already-updated mean). variance = M2 / n or M2 / (n - 1).",
    "Merge: n = na + nb; delta = mean_b - mean_a; mean = mean_a + delta * nb / n; "
    "M2 = M2a + M2b + delta**2 * na * nb / n. Handle empty operands first.",
    "Reservoir: fill with the first k items. For the item at 0-based index i >= k draw "
    "j = rng.randint(0, i); if j < k, reservoir[j] = item. Median: max-heap for the lower half "
    "(store negatives), min-heap for the upper half, sizes differing by at most one.",
]
# <<< HIDE


class RunningStats:
    def __init__(self) -> None:
        # >>> SOLUTION
        self._n = 0
        self._mean = 0.0
        self._m2 = 0.0  # sum of squared deviations from the running mean
        # === STUB
        # # TODO: keep O(1) state: a count, a running mean and M2 (sum of squared deviations).
        # raise NotImplementedError
        # <<< SOLUTION

    def push(self, x: float) -> None:
        # >>> SOLUTION
        self._n += 1
        delta = x - self._mean
        self._mean += delta / self._n
        self._m2 += delta * (x - self._mean)  # uses the UPDATED mean: keeps M2 >= 0
        # <<< SOLUTION

    @property
    def count(self) -> int:
        # >>> SOLUTION
        return self._n
        # <<< SOLUTION

    @property
    def mean(self) -> float:
        # >>> SOLUTION
        if self._n == 0:
            raise ValueError("mean of an empty stream")
        return self._mean
        # <<< SOLUTION

    def variance(self, sample: bool = False) -> float:
        # >>> SOLUTION
        if self._n == 0:
            raise ValueError("variance of an empty stream")
        if sample:
            if self._n < 2:
                raise ValueError("sample variance needs at least 2 observations")
            return self._m2 / (self._n - 1)
        return self._m2 / self._n
        # <<< SOLUTION

    def std(self, sample: bool = False) -> float:
        # >>> SOLUTION
        return math.sqrt(self.variance(sample))
        # <<< SOLUTION

    def merge(self, other: RunningStats) -> RunningStats:
        # >>> SOLUTION
        out = RunningStats()
        n = self._n + other._n
        if n == 0:
            return out
        if self._n == 0:
            out._n, out._mean, out._m2 = other._n, other._mean, other._m2
            return out
        if other._n == 0:
            out._n, out._mean, out._m2 = self._n, self._mean, self._m2
            return out
        delta = other._mean - self._mean
        out._n = n
        out._mean = self._mean + delta * other._n / n
        out._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / n
        return out
        # <<< SOLUTION


def reservoir_sample(iterable, k: int, rng: random.Random) -> list:
    # >>> SOLUTION
    if k < 0:
        raise ValueError("k must be non-negative")
    reservoir: list = []
    if k == 0:
        return reservoir
    for i, item in enumerate(iterable):
        if i < k:
            reservoir.append(item)
        else:
            j = rng.randint(0, i)  # inclusive: item i survives with probability k / (i + 1)
            if j < k:
                reservoir[j] = item
    return reservoir
    # <<< SOLUTION


class RunningMedian:
    def __init__(self) -> None:
        # >>> SOLUTION
        self._lo: list[float] = []  # max-heap of the lower half (negated values)
        self._hi: list[float] = []  # min-heap of the upper half
        # === STUB
        # # TODO: create your state: two heaps (lower half / upper half).
        # raise NotImplementedError
        # <<< SOLUTION

    def add(self, x: float) -> None:
        # >>> SOLUTION
        # Push through the lower heap so every lo element <= every hi element, then rebalance.
        heapq.heappush(self._lo, -x)
        heapq.heappush(self._hi, -heapq.heappop(self._lo))
        if len(self._hi) > len(self._lo):  # invariant: len(lo) is len(hi) or len(hi) + 1
            heapq.heappush(self._lo, -heapq.heappop(self._hi))
        # <<< SOLUTION

    def median(self) -> float:
        # >>> SOLUTION
        if not self._lo:
            raise ValueError("median of an empty stream")
        if len(self._lo) > len(self._hi):
            return float(-self._lo[0])
        return (-self._lo[0] + self._hi[0]) / 2
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why E[x^2] - E[x]^2 fails: with x ~ 1e9 + N(0, 1) both terms are ~1e18 and float64 keeps ~16
#   digits, so their difference (~1) is pure rounding noise, sometimes even negative. Welford
#   works with deviations from the mean, so the numbers stay small. Rule: never subtract two big,
#   nearly equal numbers. (Kahan summation or two-pass is the other fix; Welford is one-pass.)
# Population vs sample: n vs n - 1 (Bessel). torch.var defaults to unbiased (n - 1), numpy to n.
#   BatchNorm normalizes with the biased estimate but stores the unbiased one in running_var.
# Merge (Chan et al.): lets shards compute (n, mean, M2) independently and combine them in any
#   order: a tree reduction. This is exactly what SyncBatchNorm does across GPUs (see ds06), and
#   how metric loggers aggregate per-worker statistics. Guard n == 0 to avoid dividing by zero.
# Exponential moving average is the other "running mean" (constant weight, forgets the past):
#   mention it when asked about logging smoothed training loss.
# Reservoir sampling proof (induction): after item i (0-based) each of the first i+1 items is in
#   the reservoir with probability k/(i+1). Item i enters with k/(i+1); an earlier survivor stays
#   with (k/i) * (1 - 1/(i+1)) = k/(i+1). Off-by-one in randint bounds is the classic bug.
#   Follow-ups: weighted sampling (Efraimidis-Spirakis keys u**(1/w)), distributed reservoirs
#   (merge by sampling proportionally to stream sizes), Algorithm L to skip ahead in O(k log(n/k)).
# Running median: two heaps, O(log n) add, O(1) query. Follow-ups: sliding-window median (lazy
#   deletion or sorted container), approximate quantiles over huge streams (t-digest, P-squared,
#   GK sketch), and a streaming median when values are bounded integers (counting buckets).
# Related: ds06 (SyncBatchNorm statistics), pe08 (a streaming component under a time budget).
# <<< HIDE
