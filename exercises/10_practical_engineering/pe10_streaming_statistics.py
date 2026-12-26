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


class RunningStats:
    def __init__(self) -> None:
        # TODO: keep O(1) state: a count, a running mean and M2 (sum of squared deviations).
        raise NotImplementedError

    def push(self, x: float) -> None:
        # TODO: your code here
        raise NotImplementedError

    @property
    def count(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    @property
    def mean(self) -> float:
        # TODO: your code here
        raise NotImplementedError

    def variance(self, sample: bool = False) -> float:
        # TODO: your code here
        raise NotImplementedError

    def std(self, sample: bool = False) -> float:
        # TODO: your code here
        raise NotImplementedError

    def merge(self, other: RunningStats) -> RunningStats:
        # TODO: your code here
        raise NotImplementedError


def reservoir_sample(iterable, k: int, rng: random.Random) -> list:
    # TODO: your code here
    raise NotImplementedError


class RunningMedian:
    def __init__(self) -> None:
        # TODO: create your state: two heaps (lower half / upper half).
        raise NotImplementedError

    def add(self, x: float) -> None:
        # TODO: your code here
        raise NotImplementedError

    def median(self) -> float:
        # TODO: your code here
        raise NotImplementedError
