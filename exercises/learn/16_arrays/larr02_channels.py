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


def separate(stream: np.ndarray, channels: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
