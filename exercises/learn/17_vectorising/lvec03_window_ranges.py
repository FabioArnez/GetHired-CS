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


def window_ranges(x: np.ndarray, size: int, step: int) -> np.ndarray:
    count = (len(x) - size) // step + 1  # how many whole windows fit
    # 1. the positions of all numbers of all windows: `positions`, shape (count, size)
    # TODO: your code here
    raise NotImplementedError
    windows = x[positions]  # (count, size): one window per row
    # 2. largest minus smallest value of every window, shape (count,)
    # TODO: your code here
    raise NotImplementedError
