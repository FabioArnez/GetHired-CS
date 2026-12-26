"""larr02 · Separate Interleaved Channels  (easy · 12 min)

Lesson: One block of numbers and a shape (learn/16_arrays)
Kind: write it yourself.

Problem
-------
A recorder with several channels writes one number per channel in turn: first number of channel 0, first number of
channel 1, ..., then the second number of channel 0, and so on. `stream` is that flat array.

Return an array of shape (channels, samples) whose row k holds the numbers of channel k in the order they were
recorded.

The caller will go on writing into `stream`, so the result must not share memory with it.

Examples
--------
    separate([1, 10, 2, 20, 3, 30], 2)   ->  [[1, 2, 3], [10, 20, 30]]
    separate([7, 8, 9], 3)               ->  [[7], [8], [9]]
    separate([4, 5, 6], 1)               ->  [[4, 5, 6]]

Constraints
-----------
The length of `stream` is a multiple of `channels`, and `channels` is at least 1.

Aim for
-------
No Python loop; O(n) time for the copy.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Write down the stream for 2 channels and cut it so that every row is one moment in time. What shape is that?",
    "`stream.reshape(-1, channels)` has one row per moment and one column per channel.",
    "You want channels as rows: swap the axes with `.T`. Reshaping to (channels, -1) directly would mix them up.",
    "A reshape and a transpose are views. End with `.copy()`.",
]
# <<< HIDE


def separate(stream: np.ndarray, channels: int) -> np.ndarray:
    # >>> SOLUTION
    moments = stream.reshape(-1, channels)  # one row per moment, one column per channel
    return moments.T.copy()  # channels as rows, in memory of their own
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory for the copy; without it, O(1).
# The mistake to avoid is stream.reshape(channels, -1): the shape is right, but row 0 then holds the first numbers of
#   the stream, a mix of all channels. Ask which axis runs fastest in the block (here: the channel) and make that the
#   LAST axis of the reshape; then move it where you want it.
# stream[k::channels] gives channel k as well (a slice with a step is a view), at the price of a loop over channels.
# The same two steps, "cut, then swap axes", split attention heads later on.
# <<< HIDE
