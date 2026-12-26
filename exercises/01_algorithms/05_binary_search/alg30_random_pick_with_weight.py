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

`__init__` may take O(n) time; `pick` must take O(log n). You may use the `bisect` module.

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


class WeightedPicker:
    def __init__(self, weights: list[int], rng: random.Random | None = None) -> None:
        self.rng = rng if rng is not None else random.Random()
        # TODO: precompute whatever pick() needs
        raise NotImplementedError

    def pick(self) -> int:
        # TODO: your code here
        raise NotImplementedError
