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


def repair(
    readings: np.ndarray, low: np.ndarray, high: np.ndarray, fallback: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    # 1. `outside`: a mask of shape (times, sensors), True where a reading is outside its sensor's range
    # TODO: your code here
    raise NotImplementedError
    replaced = outside.sum(axis=0)  # (sensors,): the times disappear
    # 2. `repaired`: a new array with the fallback in the cells marked by `outside`
    # TODO: your code here
    raise NotImplementedError
    return repaired, replaced
