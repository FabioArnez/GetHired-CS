"""lvec04 · Find a Pattern in a Signal  (medium · 15 min)

Lesson: Windows without a loop (learn/17_vectorising)
Kind: write it yourself.

Problem
-------
`x` is a long array of numbers and `pattern` a short one. The pattern occurs at position i when

    |x[i + j] - pattern[j]| <= tolerance      for every j from 0 to len(pattern) - 1

Return an array with all positions at which the pattern occurs, in increasing order. Occurrences may overlap. When
there is none, or when the pattern is longer than `x`, return an empty array.

Examples
--------
    find_pattern([1, 2, 1, 2, 1, 5], [1, 2, 1], 0)          ->  [0, 2]        (they overlap)
    find_pattern([1.0, 2.1, 0.9, 5.0], [2.0, 1.0], 0.25)    ->  [1]
    find_pattern([1, 2, 3], [3, 2], 0)                      ->  []
    find_pattern([1, 2], [1, 2, 3], 9)                      ->  []

Constraints
-----------
The pattern has at least one number, and tolerance >= 0. `x` may be empty. The result has shape (occurrences,) and
holds integers.

Aim for
-------
No Python loop; O(len(x) * len(pattern)) work.
"""

from __future__ import annotations

import numpy as np


def find_pattern(x: np.ndarray, pattern: np.ndarray, tolerance: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
