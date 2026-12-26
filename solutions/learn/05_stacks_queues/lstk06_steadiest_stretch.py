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

# >>> HIDE
from collections import deque

HINTS = [
    "You need the lowest and the highest reading of every window. A sum can be updated when the window "
    "slides. A minimum and a maximum cannot, but each can be kept ready at the front of a deque.",
    "Use two deques of positions. In `low` the readings rise from front to back, exactly as in the lesson, "
    "so its front is the window's lowest. `high` is the mirror image: its readings fall, and its front is "
    "the window's highest.",
    "For `high`, flip the comparison of step 1: `while high and readings[high[-1]] <= x: high.pop()`. Steps "
    "2 and 3 are the same for both deques.",
    "Once the window is full (`j >= k - 1`), the spread is `readings[high[0]] - readings[low[0]]`. Keep the "
    "smallest one you see.",
]
# <<< HIDE


def smallest_spread(readings: list[int], k: int) -> int:
    # >>> SOLUTION
    low: deque[int] = deque()  # positions; readings rise from front to back, the front is the window's lowest
    high: deque[int] = deque()  # positions; readings fall from front to back, the front is the window's highest
    best: int | None = None
    for j, x in enumerate(readings):
        while low and readings[low[-1]] >= x:  # 1. drop from the back what the new item beats
            low.pop()
        low.append(j)  # 2. the new item joins at the back
        while high and readings[high[-1]] <= x:  # the same two steps with the comparison flipped
            high.pop()
        high.append(j)
        if low[0] <= j - k:  # 3. drop from the front what has left the window
            low.popleft()
        if high[0] <= j - k:
            high.popleft()
        if j >= k - 1:  # the window is full
            spread = readings[high[0]] - readings[low[0]]  # 4. read the fronts
            if best is None or spread < best:
                best = spread
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. Each position enters each deque once and leaves it at most once. O(k) space.
# The twist: two deques kept in order at the same time, one for the lowest and one for the highest. The
#   second is the first with the comparison flipped. Nothing else changes, which is the point: the four steps
#   are the same for "smallest" and for "largest".
# The two deques hold different positions. A reading that can no longer be the lowest may still be the
#   highest, so each deque drops what it does not need on its own.
# Do not read a front before the window is full: for j < k - 1 there is no stretch of k readings yet.
# k = 1: every window is one reading, both fronts are that reading, and the spread is 0.
# The slow way: `max(readings[i:i + k]) - min(readings[i:i + k])` for every i. With n = 100,000 and
#   k = 50,000 that is about five thousand million comparisons.
# Another way that is fast enough: two heaps of (value, position) pairs, throwing away tops that have left
#   the window. That is O(n log n), and more code.
# Follow-up: the longest stretch whose spread is at most d. The same two deques, inside a window that grows
#   on the right and shrinks on the left while the spread is too large.
# Related in the gym: alg18 asks for one of the two deques on its own.
# <<< HIDE
