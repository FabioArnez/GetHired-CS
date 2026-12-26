"""larr04 · Every Row from 0 to 1  (easy · 12 min)

Lesson: An axis is a direction (learn/16_arrays)
Kind: write it yourself.

Problem
-------
Each row of `x`, shape (rows, columns), holds the readings of one instrument, and every instrument has a scale of its
own. Bring all rows to the same scale: within each row the smallest reading becomes 0, the largest becomes 1, and the
others keep their relative distances. With `low` and `high` the smallest and the largest number of its own row, a
reading v becomes (v - low) / (high - low).

A row in which all readings are equal has no such scale. It becomes a row of zeros.

Return a new float array of the same shape. Do not change `x`.

Useful: `np.where(condition, a, b)` builds an array that takes `a` where the condition is True and `b` elsewhere.

Examples
--------
    scale_rows([[2, 4, 3], [10, 30, 50]])   ->  [[0.0, 1.0, 0.5], [0.0, 0.5, 1.0]]
    scale_rows([[7, 7, 7], [0, 1, 4]])      ->  [[0.0, 0.0, 0.0], [0.0, 0.25, 1.0]]

Constraints
-----------
`x` is an array of integers or floats with at least one column. The function must not cause a warning about a division
by zero.

Aim for
-------
No Python loop; O(n) time for n numbers.
"""

from __future__ import annotations

import numpy as np


def scale_rows(x: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
