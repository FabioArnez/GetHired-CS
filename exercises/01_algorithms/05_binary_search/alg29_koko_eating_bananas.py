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


def min_eating_speed(piles: list[int], h: int) -> int:
    # TODO: your code here
    raise NotImplementedError
