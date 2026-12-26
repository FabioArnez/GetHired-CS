"""alg30 · Random Pick with Weight  (medium · 25 min)

Pattern: prefix sums + binary search = inverse-CDF sampling          Similar: LeetCode 528
Why it matters: this is exactly how you sample a token from a softmax (torch.multinomial, top-p
sampling after sorting), draw from a replay buffer with priorities, or resample particles in a
particle filter: build the CDF once, then map a uniform number through it with a binary search.
Knowing the O(n) build / O(log n) draw trade-off (and the alias method) is a good ML-systems signal.

Problem
-------
Implement a class `WeightedPicker(weights, rng=None)`:

  * `weights`: list of non-negative ints with a positive sum. Index i must be returned with
    probability weights[i] / sum(weights); an index with weight 0 must never be returned.
  * `rng`: any object with a `.random()` method returning a float in [0, 1). If None, use a new
    `random.Random()`.
  * `pick() -> int`: return a random index. Call `rng.random()` exactly once per pick and map
    u = rng.random() through the inverse CDF: with prefix sums P[i] = weights[0] + ... + weights[i]
    and total W = P[-1], return the index i with P[i-1] <= u * W < P[i] (where P[-1] is taken as 0
    for i = 0). This fixes the answer for a given u, so the tests can feed known values of u.

{{`__init__` :: The constructor :: `new`}} may take O(n) time; `pick` must take O(log n). You may use {{the `bisect` module :: `upper_bound` and `lower_bound` :: `partition_point`}}.

Examples
--------
    WeightedPicker([1, 3]).pick()     ->  0 with probability 1/4, 1 with probability 3/4
    With weights [1, 3] (P = [1, 4], W = 4):
        u = 0.0  ->  u*W = 0.0  ->  0
        u = 0.25 ->  u*W = 1.0  ->  1       (the interval of index 0 is [0, 1), open on the right)
        u = 0.9  ->  u*W = 3.6  ->  1
    With weights [0, 2] (P = [0, 2]): every u gives 1, including u = 0.0.

Constraints
-----------
1 <= len(weights) <= 10^5 (at least one positive weight), up to 10^5 calls to pick.

Aim for
-------
O(n) preprocessing, O(log n) per pick, O(n) memory.
"""

from __future__ import annotations

import random

# >>> HIDE
import bisect
from itertools import accumulate

HINTS = [
    "Lay the weights end to end on a line of length W = sum(weights): index i owns a segment of length "
    "weights[i]. A uniform point on the line lands in segment i with the right probability.",
    "The segment ends are the prefix sums P[i]. Given x = u * W, you need the first i with P[i] > x: a "
    "sorted list and a 'first True' query - binary search.",
    "{{In __init__ store self.prefix = list(itertools.accumulate(weights)) and self.rng. In pick: x "
    "= self.rng.random() * self.prefix[-1]; return bisect.bisect_right(self.prefix, x). bisect_right "
    "(not bisect_left) is what skips zero-weight indices and puts x = P[i] in the next segment. :: "
    "In the constructor store the prefix sums (partial_sum) and random. In pick: x = random() * "
    "prefix.back(); return the position of upper_bound(prefix.begin(), prefix.end(), x). upper_bound "
    "(not lower_bound) is what skips zero-weight indices and puts x = P[i] in the next segment. :: "
    "In new store the prefix sums and random. In pick: x = (self.random)() * the last prefix sum; "
    "return self.prefix.partition_point(|&p| p <= x). <= (not <) is what skips zero-weight indices "
    "and puts x = P[i] in the next segment.}}",
]
# <<< HIDE


class WeightedPicker:
    def __init__(self, weights: list[int], rng: random.Random | None = None) -> None:
        # >>> SOLUTION
        self.rng = rng if rng is not None else random.Random()
        self.prefix = list(accumulate(weights))  # P[i] = weights[0] + ... + weights[i], non-decreasing
        self.total = self.prefix[-1]
        # === STUB
        # self.rng = rng if rng is not None else random.Random()
        # # TODO: precompute whatever pick() needs
        # raise NotImplementedError
        # <<< SOLUTION

    def pick(self) -> int:
        # >>> SOLUTION
        x = self.rng.random() * self.total  # uniform point on [0, W)
        # First i with P[i] > x. bisect_right puts x == P[i] into the NEXT segment (intervals are
        # [P[i-1], P[i])), which also means zero-width segments (weight 0) are never chosen.
        return bisect.bisect_right(self.prefix, x)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) to build the prefix sums, O(log n) per pick, O(n) memory.
# Inverse-CDF sampling: if F is a CDF and U ~ Uniform[0, 1), then F^{-1}(U) ~ F. For a discrete
#   distribution F^{-1}(u) = the first i with CDF[i] > u, which is the bisect above. Sampling a token
#   from softmax probabilities is the same thing (torch.multinomial; top-p = sort, cumsum, cut).
# bisect_right vs bisect_left: with P = [0, 2] (weights [0, 2]) and u = 0.0, bisect_left returns 0 -
#   an index with weight 0. The boundary x = P[i] must belong to index i + 1.
# Floating point: u * W < W always holds for u < 1 in practice, but with huge float weights and
#   rounding you can guard with min(index, n - 1).
# Common bugs:
#   * Recomputing the prefix sums (or calling random.choices(range(n), weights)) inside pick: O(n)
#     per pick. random.Random.choices(..., cum_weights=prefix) is O(log n) - it does exactly this
#     bisect internally - but it needs a full random.Random, not just an object with .random().
#   * Linear scan over the CDF: O(n) per pick.
# Integer variant (common in LeetCode-style answers): x = randint(1, W), then the first i with
#   P[i] >= x (bisect_left). Same distribution, different boundary convention; this exercise fixes the
#   float convention so the tests can feed known values of u.
# Follow-ups interviewers ask:
#   * O(1) per pick?  Walker's alias method: O(n) setup, then one uniform index + one biased coin.
#   * Weights change over time (prioritised replay)?  A Fenwick tree / sum-tree: O(log n) update
#     and O(log n) sample by descending the tree with the residual mass.
#   * Sample k items without replacement?  Remove and update in a sum-tree, or Efraimidis-Spirakis
#     keys u^(1/w) and take the k largest.
#   * Streaming weights, sample one item?  Weighted reservoir sampling.
# Related: alg26 (the bisect_left / bisect_right distinction in action).
# <<< HIDE
