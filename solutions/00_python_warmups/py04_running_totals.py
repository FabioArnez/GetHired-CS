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

# >>> HIDE
HINTS = [
    "itertools.accumulate(xs) yields running sums; accumulate(xs, max) yields running maxima.",
    "Consecutive pairs: zip(xs, xs[1:]) or itertools.pairwise(xs) (Python 3.10+).",
    "first_index_exceeding: for i, total in enumerate(itertools.accumulate(xs)): ... return -1 at the end.",
]
# <<< HIDE


def running_totals(xs: list[float]) -> list[float]:
    # >>> SOLUTION
    return list(itertools.accumulate(xs))
    # <<< SOLUTION


def running_max(xs: list[float]) -> list[float]:
    # >>> SOLUTION
    return list(itertools.accumulate(xs, max))  # any binary function works: max, min, operator.mul
    # <<< SOLUTION


def diffs(xs: list[float]) -> list[float]:
    # >>> SOLUTION
    return [b - a for a, b in itertools.pairwise(xs)]  # same as zip(xs, xs[1:]) without the copy
    # <<< SOLUTION


def first_index_exceeding(xs: list[float], threshold: float) -> int:
    # >>> SOLUTION
    # Lazy: accumulate yields one total at a time, so we stop as soon as we find the answer.
    for i, total in enumerate(itertools.accumulate(xs)):
        if total > threshold:
            return i
    return -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time for each function. accumulate and pairwise are lazy iterators
#   (O(1) extra memory until you wrap them in list()).
# zip(xs, xs[1:]) builds a copy of xs (O(n) memory); pairwise does not, and also works on
#   generators, which cannot be sliced. zip stops at the shorter input, which is what makes
#   the "pairs of neighbours" idiom work (3.10+: zip(..., strict=True) raises instead).
# accumulate(xs, initial=0) prepends 0: the "prefix sum with a leading zero" used to get any
#   range sum in O(1): sum(xs[i:j]) == P[j] - P[i] with P = [0, xs0, xs0+xs1, ...].
#   That identity is the whole idea behind alg08 (subarray sum equals k).
# Pitfall: with negative values the running total is not monotone, so you cannot binary
#   search it. If all xs >= 0, totals are sorted and bisect.bisect_right(totals, threshold)
#   answers first_index_exceeding in O(log n) per query after O(n) preprocessing (py06).
# Inverse relationship worth saying out loud: diffs(running_totals(xs)) == xs[1:].
#   (Discrete derivative and integral; numpy: np.cumsum and np.diff.)
# Follow-ups: running mean of the last k values (py12, deque); 2-D prefix sums for
#   rectangle sums in O(1) (integral images in vision).
# <<< HIDE
