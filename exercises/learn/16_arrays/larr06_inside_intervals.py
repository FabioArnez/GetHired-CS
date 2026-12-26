"""larr06 · Which Interval Holds Which Number  (easy · 15 min)

Lesson: Shapes that stretch: broadcasting (learn/16_arrays)
Kind: write it yourself.

Problem
-------
`numbers` has shape (n,). `intervals` has shape (m, 2): each row is one interval [start, end). The start belongs to the
interval and the end does not, as in a slice.

Return two arrays:

  * `inside`, shape (n, m), of booleans: `inside[i, j]` is True if interval j contains number i;
  * `count`, shape (n,), of integers: how many of the intervals contain number i.

Examples
--------
    numbers = [2, 5, 7, 20],  intervals = [[0, 5], [1, 8], [5, 6]]
    find_inside(numbers, intervals)
        ->  inside [[True, True, False], [False, True, True], [False, True, False], [False, False, False]]
            count  [2, 2, 1, 0]

Constraints
-----------
The intervals come in any order and may overlap. n and m may be 0: with n = 4 and m = 0 the shapes are (4, 0) and (4,).

Aim for
-------
No Python loop; O(n * m) time and memory.
"""

from __future__ import annotations

import numpy as np


def find_inside(numbers: np.ndarray, intervals: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError
