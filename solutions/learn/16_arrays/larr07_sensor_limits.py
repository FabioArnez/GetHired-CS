"""larr07 · Repair Readings Outside a Sensor's Range  (easy · 8 min)

Lesson: Pick, mask and rank (learn/16_arrays)
Kind: complete the missing lines.

Problem
-------
`readings` has shape (times, sensors): one row per moment, one column per sensor. Sensor s can only measure values from
`low[s]` to `high[s]`, both included. A reading outside that range is a fault, and must be replaced by `fallback[s]`,
the value that is assumed for this sensor when it fails.

Return two things:

* the repaired readings, a new array of shape (times, sensors); `readings` itself must not change;
* how many readings of each sensor were replaced, an array of whole numbers of shape (sensors,).

Examples
--------
    readings = [[5., 70.], [-1., 50.], [9., 101.]]
    low = [0., 40.]    high = [8., 100.]    fallback = [4., 60.]

    repair(readings, low, high, fallback)
        ->  [[5., 70.], [4., 50.], [4., 60.]]   and   [2, 1]

Shapes
------
    readings (times, sensors) float;  low, high, fallback (sensors,) float

Aim for
-------
No Python loop. O(times * sensors) time and memory.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "A reading is bad if it is below its sensor's low OR above its sensor's high. How do you combine two masks?",
    "`readings < low` compares (times, sensors) with (sensors,): the last axes line up, so every column meets its "
    "own limit.",
    "`outside = (readings < low) | (readings > high)`, with the parentheses.",
    "`np.where(outside, fallback, readings)` takes the fallback of the column where `outside` is true, and is a new array.",
]
# <<< HIDE


def repair(
    readings: np.ndarray, low: np.ndarray, high: np.ndarray, fallback: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    # 1. `outside`: a mask of shape (times, sensors), True where a reading is outside its sensor's range
    # >>> SOLUTION
    outside = (readings < low) | (readings > high)
    # <<< SOLUTION
    replaced = outside.sum(axis=0)  # (sensors,): the times disappear
    # 2. `repaired`: a new array with the fallback in the cells marked by `outside`
    # >>> SOLUTION
    repaired = np.where(outside, fallback, readings)
    # <<< SOLUTION
    return repaired, replaced


# >>> HIDE
# Notes
# -----
# Complexity: O(times * sensors) time and memory. Two comparisons, one "or", one where: each is one pass.
# The twist: limits and fallbacks are one number per COLUMN. A shape of (sensors,) lines up with the last axis by itself;
#   one number per ROW (one limit for every moment) would have to be written as limit[:, None], shape (times, 1).
# `readings[outside] = fallback` cannot work: the left side has one axis with as many cells as there are faults, the
#   right side has one cell per sensor. np.where keeps the grid, so every cell still knows its column.
# To pull a value back to the nearest limit instead, use np.clip(readings, low, high).
# NaN: every comparison with NaN is False, so NaN < low and NaN > high both say "fine". Writing the mask the other way
#   round, ~((readings >= low) & (readings <= high)), counts a NaN as a fault.
# np.where evaluates both of its value arguments completely before it chooses.
# <<< HIDE
