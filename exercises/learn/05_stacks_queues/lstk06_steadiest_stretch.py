"""lstk06 · The Steadiest Stretch  (medium · 20 min)

Lesson: Queues: first come, first served, and the best of a moving window (learn/05_stacks_queues)
Kind: write it yourself.

Problem
-------
A sensor gives one reading per minute. The spread of a stretch of readings is its highest reading minus its
lowest. Return the smallest spread of any `k` readings in a row.

Examples
--------
    smallest_spread([4, 9, 6, 7, 3, 8], 3)  ->  3
        the stretches of 3 are (4, 9, 6), (9, 6, 7), (6, 7, 3) and (7, 3, 8), with spreads 5, 3, 4 and 5
    smallest_spread([1, 5, 2, 8], 1)        ->  0      (a single reading has spread 0)
    smallest_spread([1, 5, 2, 8], 4)        ->  7      (the whole list is the only stretch)
    smallest_spread([3, 3, 3], 2)           ->  0

Constraints
-----------
1 <= k <= len(readings) <= 10^5. Readings are integers, may be negative and may repeat.

Aim for
-------
O(n) time whatever `k` is, and O(k) extra space. Taking `max` and `min` of every stretch is O(n k).
"""

from __future__ import annotations


def smallest_spread(readings: list[int], k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
