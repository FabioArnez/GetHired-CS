"""lvec09 · Uniform Numbers Become a Triangle  (easy · 10 min)

Lesson: Random numbers you can reason about (learn/17_vectorising)
Kind: complete the missing lines.

Problem
-------
A planner gives three numbers for the duration of a task: the shortest possible time `low`, the most likely time
`peak` and the longest possible time `high`. The density is a triangle: it climbs in a straight line from 0 at `low`
to its highest point at `peak`, and falls in a straight line back to 0 at `high`.

`u` holds uniform numbers between 0 and 1. Turn each of them into a duration by reading the cumulative curve
backwards. The random numbers are an argument, so the result is exact and the function itself is not random.

With width = high - low, the cumulative curve F(x) (the area to the left of x) is

    left of the peak:    F(x) = (x - low) ** 2 / (width * (peak - low))
    right of the peak:   F(x) = 1 - (high - x) ** 2 / (width * (high - peak))
    at the peak:         F(peak) = (peak - low) / width

Examples
--------
    from_triangle(np.array([0.0, 0.0625, 0.25, 0.8125]), low=1, peak=2, high=5)   ->  [1.0, 1.5, 2.0, 3.5]
    from_triangle(np.array([0.5]), low=0, peak=2, high=4)                         ->  [2.0]

Shapes
------
`u` has shape (n,) with values from 0 (included) to 1 (not included); the result has shape (n,).
low <= peak <= high and low < high, so one of the two sides may be missing.

Aim for
-------
No Python loop over the numbers: compute both sides for the whole array, then choose.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Take the left formula, write u in place of F(x), and solve for x. Do the same with the right formula.",
    "Left: (x - low) ** 2 = u * width * (peak - low). Take the root and remember that x is not below low.",
    "Right: (high - x) ** 2 = (1 - u) * width * (high - peak), and x is not above high.",
    "Which side a number belongs to is decided on the ruler of u: left when u is below share_left. "
    "np.where(condition, a, b) chooses element by element.",
]
# <<< HIDE


def from_triangle(u: np.ndarray, low: float, peak: float, high: float) -> np.ndarray:
    width = high - low
    # 1. accumulate: how much of the area lies left of the peak
    share_left = (peak - low) / width
    # 2. read each side of the curve backwards, for every number in u: `left` and `right`, both of shape (n,)
    # >>> SOLUTION
    left = low + np.sqrt(u * width * (peak - low))
    right = high - np.sqrt((1 - u) * width * (high - peak))
    # <<< SOLUTION
    # 3. for every number, return the value from the side on which it falls
    # >>> SOLUTION
    return np.where(u < share_left, left, right)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory.
# The twist: the curve has two formulas, and the choice between them is made with u (compared with an area), not with x.
#   Comparing u with `peak` mixes up a probability and a duration; it gives wrong numbers without any error.
# Both sides are computed for all numbers and half of the work is thrown away. That is normal for np.where. It is safe
#   here because neither root is ever taken of a negative number.
# At u = share_left both sides give exactly the peak, so it does not matter who owns that border.
# rng.triangular(low, peak, high, size) draws from the same distribution.
# <<< HIDE
