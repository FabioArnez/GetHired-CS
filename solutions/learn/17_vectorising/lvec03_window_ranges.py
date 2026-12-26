"""lvec03 · How Much Does It Move in Every Window?  (easy · 8 min)

Lesson: Windows without a loop (learn/17_vectorising)
Kind: complete the missing lines.

Problem
-------
`x` is an array with one axis. Windows of `size` neighbouring numbers start at positions 0, step, 2 * step, ...;
only whole windows count. For every window return its range: the largest value in it minus the smallest.

The result has shape (windows,).

Examples
--------
    window_ranges([4, 1, 3, 8, 7, 7], 3, 1)   ->  [3, 7, 5, 1]     windows 4 1 3 | 1 3 8 | 3 8 7 | 8 7 7
    window_ranges([4, 1, 3, 8, 7, 7], 3, 2)   ->  [3, 5]           windows 4 1 3 | 3 8 7   (the last 7 is left over)
    window_ranges([5, 2], 2, 4)               ->  [3]

Constraints
-----------
1 <= size <= len(x), step >= 1. Do not loop over the windows.

Aim for
-------
One array of positions, one row per window; O(windows * size) work.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Window number w starts at position w * step. What are the positions of its other numbers?",
    "Make the starts a column with `[:, None]` and add the offsets `np.arange(size)`: broadcasting fills the table.",
    "`positions = step * np.arange(count)[:, None] + np.arange(size)` has shape (count, size).",
    "Step 2 needs two reductions along the axis that runs inside a window, axis 1, and their difference.",
]
# <<< HIDE


def window_ranges(x: np.ndarray, size: int, step: int) -> np.ndarray:
    count = (len(x) - size) // step + 1  # how many whole windows fit
    # 1. the positions of all numbers of all windows: `positions`, shape (count, size)
    # >>> SOLUTION
    starts = step * np.arange(count)  # (count,)
    positions = starts[:, None] + np.arange(size)  # (count, 1) + (size,) -> (count, size)
    # <<< SOLUTION
    windows = x[positions]  # (count, size): one window per row
    # 2. largest minus smallest value of every window, shape (count,)
    # >>> SOLUTION
    return windows.max(axis=1) - windows.min(axis=1)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(count * size) time and memory, for the positions and for the copied windows.
# A view saves the memory: every step-th row of np.lib.stride_tricks.sliding_window_view(x, size) holds the same
#   windows, and nothing is copied.
# The twist: a range is not a sum, so running totals do not help. The largest and the smallest value are two separate
#   reductions over the same rows; np.ptp(windows, axis=1) ("peak to peak") does both in one call.
# axis=0 would run without an error and compare the first numbers of all windows with each other: check that the
#   result has one number per window.
# <<< HIDE
