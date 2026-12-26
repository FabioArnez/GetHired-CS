"""larr01 · Cut a Signal into Frames  (easy · 8 min)

Lesson: One block of numbers and a shape (learn/16_arrays)
Kind: complete the missing lines.

Problem
-------
`signal` is an array with one axis. Cut it into frames of `size` consecutive numbers, without overlap, and return
them as the rows of an array of shape (number of frames, size). Numbers at the end that do not fill a whole frame
are dropped.

Examples
--------
    cut_frames([1, 2, 3, 4, 5, 6, 7], 3)   ->  [[1, 2, 3], [4, 5, 6]]     (7 is dropped)
    cut_frames([1, 2, 3, 4], 2)            ->  [[1, 2], [3, 4]]
    cut_frames([1, 2], 5)                  ->  an array of shape (0, 5)

Constraints
-----------
`size` is at least 1. Do not loop over the numbers.

Aim for
-------
No Python loop. Both steps can be views, so the cost does not depend on the length of the signal.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "How many whole frames fit? Integer division: `len(signal) // size`.",
    "Keep the first `count * size` numbers with a slice: `signal[: count * size]`.",
    "The numbers are already in reading order, so one reshape to (count, size) does the cutting.",
]
# <<< HIDE


def cut_frames(signal: np.ndarray, size: int) -> np.ndarray:
    count = len(signal) // size  # how many whole frames there are
    # 1. drop the numbers at the end that do not fill a frame
    # >>> SOLUTION
    whole = signal[: count * size]
    # <<< SOLUTION
    # 2. cut what is left into rows of `size` numbers and return it
    # >>> SOLUTION
    return whole.reshape(count, size)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(1) time and memory: a slice and a reshape are both views of the caller's block.
# whole.reshape(-1, size) does the same: 6 numbers in rows of 3 can only be 2 rows. Without step 1 the reshape raises
#   ValueError as soon as the length is not a multiple of `size`.
# The result is a view: writing into a frame writes into the signal. Return `.copy()` if the caller must not see that.
# <<< HIDE
