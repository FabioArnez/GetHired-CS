"""alg29 · Koko Eating Bananas  (medium · 25 min)

Pattern: binary search on the answer (monotone feasibility)          Similar: LeetCode 875
Why it matters: there is no sorted array here - you binary-search over the space of possible
answers, because "is speed k fast enough?" is monotone in k. This is the move behind "largest
batch size that fits in memory", "smallest threshold with FPR <= 5%" (OoD detection, conformal
calibration) and every capacity/shipping/split-array problem in coding loops.

Problem
-------
There are piles of bananas, `piles[i]` bananas in pile i, and `h` hours before the guards return.
Every hour Koko chooses one pile and eats up to k bananas from it; if the pile has fewer than k
left she finishes it and eats nothing else that hour. Return the smallest integer speed k >= 1
that lets her finish all piles within h hours.

Speed k needs sum(ceil(p / k) for p in piles) hours.

Examples
--------
    min_eating_speed([3, 6, 7, 11], 8)        ->  4     hours at k=4: 1+2+2+3 = 8
    min_eating_speed([30, 11, 23, 4, 20], 5)  ->  30    one pile per hour: k = max(piles)
    min_eating_speed([30, 11, 23, 4, 20], 6)  ->  23
    min_eating_speed([10], 3)                 ->  4     k=3 needs 4 hours, k=4 needs 3

Constraints
-----------
1 <= len(piles) <= 10^4, len(piles) <= h <= 10^9, 1 <= piles[i] <= 10^9 (so an answer exists).

Aim for
-------
O(n log(max(piles))) time, O(1) extra space. Trying k = 1, 2, 3, ... is the baseline to state.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "If speed k is fast enough, is k + 1 also fast enough? What does that say about the set of valid k?",
    "Valid speeds form a range [answer, infinity): the check hours(k) <= h is False...False True...True "
    "over k = 1, 2, 3, .... Binary search for the first True, like a lower bound.",
    "Search k in [1, max(piles)] (max(piles) always works since h >= len(piles)). hours(k) = "
    "{{sum((p + k - 1) // k for p in piles) :: the sum of (p + k - 1) / k over all piles, added up "
    "in 64 bits}}. If hours(mid) <= h: hi = mid, else lo = mid + 1.",
]
# <<< HIDE


def min_eating_speed(piles: list[int], h: int) -> int:
    # >>> SOLUTION
    def hours(k: int) -> int:
        return sum((p + k - 1) // k for p in piles)  # integer ceil(p / k), no floats

    lo, hi = 1, max(piles)  # the answer is in [lo, hi]: max(piles) needs len(piles) <= h hours
    while lo < hi:
        mid = (lo + hi) // 2
        if hours(mid) <= h:
            hi = mid  # mid is fast enough; maybe a slower speed is too
        else:
            lo = mid + 1  # too slow: every speed <= mid is too slow
    return lo
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n log M) time with M = max(piles) (about 30 feasibility checks for M = 10^9),
#   O(1) space.
# Recipe for "binary search on the answer":
#   1. Say what the answer ranges over (here speeds 1..max(piles)).
#   2. Write feasible(x) and argue it is monotone (faster never hurts).
#   3. Find the first feasible x with the "first True" template (or the last feasible x for
#      maximization problems: search for the first infeasible one and subtract 1).
# Common bugs:
#   * lo = 0: then hours(0) divides by zero.
#   * Float ceil: math.ceil(p / k) is fine here but can round wrongly for huge ints; (p + k - 1) // k
#     is exact.
#   * Using hi = sum(piles) or 10^9 is fine for correctness, only a few more iterations.
# Follow-ups interviewers ask:
#   * Ship packages within D days (LeetCode 1011) / split array largest sum (LeetCode 410)?  Same
#     pattern: search the capacity, feasibility is a greedy pass.
#   * Real-valued answer (e.g. a threshold)?  Bisection for a fixed number of iterations or until
#     hi - lo < eps.
#   * Can you avoid recomputing the sum?  Not easily; O(n log M) is the expected answer.
# Related: alg26 and alg28 (the same first-True template over indices instead of answers).
# <<< HIDE
