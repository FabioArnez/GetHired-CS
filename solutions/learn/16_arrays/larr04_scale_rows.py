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

# >>> HIDE
HINTS = [
    "'Of its own row': the rows stay and the columns go. Which axis is that, and must the result line up with `x`?",
    "low = x.min(axis=1, keepdims=True) has shape (rows, 1). The largest number of each row works the same way.",
    "In a row of equal readings, x - low is 0 everywhere already. Only the division is in the way: 0 / 0.",
    "Divide by the span where it is above 0 and by 1 where it is 0: np.where(span > 0, span, 1).",
]
# <<< HIDE


def scale_rows(x: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    low = x.min(axis=1, keepdims=True)  # (rows, 1)
    span = x.max(axis=1, keepdims=True) - low  # (rows, 1)
    safe = np.where(span > 0, span, 1)  # a constant row divides its zeros by 1
    return (x - low) / safe  # (rows, columns)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory for n numbers: two reductions, one subtraction, one division.
# The twist is the row of equal numbers. (x - low) / span would give 0 / 0, which is nan and a warning. Replacing the
#   zero before the division is cleaner than repairing the nan afterwards: np.nan_to_num would also hide a nan that
#   was in the data.
# Adding a small constant to the span is common as well, but the largest reading then no longer becomes exactly 1.
# Scaling each column instead (one feature over many examples) is the same code with axis=0. For new data one then
#   reuses the low and high of the training data.
# <<< HIDE
