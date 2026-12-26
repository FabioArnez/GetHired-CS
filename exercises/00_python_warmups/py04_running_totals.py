"""py04 · Running Totals and Pairwise Differences  (easy · 10 min)

Skills: itertools.accumulate, zip(xs, xs[1:]) / itertools.pairwise, enumerate      Similar: LeetCode 1480
Why it matters: prefix sums and consecutive differences are the raw material of many array
problems (alg08 subarray sums, sliding windows, time-series features). Writing them without
index arithmetic removes a whole class of off-by-one bugs.

Problem
-------
xs is a list of numbers (ints or floats, possibly negative).

  * running_totals(xs) -> list      out[i] = xs[0] + xs[1] + ... + xs[i]
  * running_max(xs) -> list         out[i] = max(xs[0], ..., xs[i])
  * diffs(xs) -> list               out[i] = xs[i + 1] - xs[i]; length len(xs) - 1 ([] if len(xs) < 2)
  * first_index_exceeding(xs, threshold) -> int
        The smallest i whose running total is strictly greater than threshold, or -1 if none.

Examples
--------
    running_totals([3, 1, 4, 1, 5])             ->  [3, 4, 8, 9, 14]
    running_max([3, 1, 4, 1, 5])                ->  [3, 3, 4, 4, 5]
    diffs([3, 1, 4, 1, 5])                      ->  [-2, 3, -3, 4]
    first_index_exceeding([3, 1, 4, 1, 5], 8)   ->  3        (totals 3, 4, 8, 9: 9 is the first > 8)
    first_index_exceeding([1, 1], 5)            ->  -1

Constraints
-----------
0 <= len(xs) <= 10^5.

Aim for
-------
One pass each, no `range(len(xs))`. Most of these are one line with the right tool.
"""

from __future__ import annotations

import itertools


def running_totals(xs: list[float]) -> list[float]:
    # TODO: your code here
    raise NotImplementedError


def running_max(xs: list[float]) -> list[float]:
    # TODO: your code here
    raise NotImplementedError


def diffs(xs: list[float]) -> list[float]:
    # TODO: your code here
    raise NotImplementedError


def first_index_exceeding(xs: list[float], threshold: float) -> int:
    # TODO: your code here
    raise NotImplementedError
