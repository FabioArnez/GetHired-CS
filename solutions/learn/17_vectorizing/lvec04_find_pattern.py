"""lvec04 · Find a Pattern in a Signal  (medium · 15 min)

Lesson: Windows without a loop (learn/17_vectorizing)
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

# >>> HIDE
HINTS = [
    "Every possible position i is the start of a window as long as the pattern. How many are there, and when none?",
    "With the windows as rows, shape (windows, k), the pattern (k,) lines up with every row: subtract and broadcast.",
    "Comparing with the tolerance gives True or False for every cell. A row counts only if ALL its cells are True.",
    "`np.nonzero(hits)[0]` turns one True or False per window into the positions of the True ones.",
]
# <<< HIDE


def find_pattern(x: np.ndarray, pattern: np.ndarray, tolerance: float) -> np.ndarray:
    # >>> SOLUTION
    k = len(pattern)
    if k > len(x):  # not a single window fits
        return np.array([], dtype=int)
    windows = np.lib.stride_tricks.sliding_window_view(x, k)  # (len(x) - k + 1, k), a view
    close = np.abs(windows - pattern) <= tolerance  # (windows, k): the pattern is compared with every row
    return np.nonzero(close.all(axis=1))[0]  # the windows in which every place is close
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * k) time. The view costs nothing, but the difference is a new array of (n - k + 1) * k numbers.
# With positions in place of the view: x[np.arange(len(x) - k + 1)[:, None] + np.arange(k)]. np.arange of a negative
#   number is empty, so with this form the case "pattern longer than x" needs no line of its own.
# The twist: the statistic of a window is a yes or no. `all` along the last axis is a reduction like `max`, and
#   np.abs(windows - pattern).max(axis=1) <= tolerance says the same.
# A weighted sum with the pattern as weights is a different question: it is large where the signal is large, not only
#   where it looks like the pattern.
# <<< HIDE
