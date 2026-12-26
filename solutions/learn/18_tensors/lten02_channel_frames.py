"""lten02 · Frames of an Interleaved Recording  (medium · 15 min)

Lesson: From arrays to tensors (learn/18_tensors)
Kind: write it yourself.

Problem
-------
`stream` has shape (recordings, numbers): one recording per row. A recorder with several channels writes one number per
channel at every moment, so a row holds moment 0 of channel 0, moment 0 of channel 1, ..., then moment 1 of channel 0,
and so on.

Cut every recording into frames of `size` consecutive moments, without overlap. Inside a frame, put the numbers channel
by channel: first the `size` numbers of channel 0 in order of time, then those of channel 1, and so on.

Return a tensor of shape (recordings, frames, channels * size).

Examples
--------
    stream = [[1, 10, 2, 20, 3, 30, 4, 40]]             1 recording, 2 channels, 4 moments

    channel_frames(stream, channels=2, size=2)  ->  [[[1, 2, 10, 20], [3, 4, 30, 40]]]
    channel_frames(stream, channels=2, size=4)  ->  [[[1, 2, 3, 4, 10, 20, 30, 40]]]
    channel_frames(stream, channels=2, size=1)  ->  [[[1, 10], [2, 20], [3, 30], [4, 40]]]

Constraints
-----------
Every row holds a whole number of frames, so its length is a multiple of channels * size. `channels` and `size` are at
least 1. Do not change `stream`.

Aim for
-------
No Python loop. Write the shape of every intermediate tensor beside its line.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "The axis of the numbers hides three axes: frame, moment within the frame, channel. Which one changes at every step?",
    "Split in the order in which the numbers lie, the fastest last: (recording, frame, moment, channel).",
    "In the result the moments run fastest and the channels slower. So move the axes to (recording, frame, channel, moment).",
    "Then channel and moment stand side by side in the right order: merge them into one axis of length channels * size.",
]
# <<< HIDE


def channel_frames(stream: torch.Tensor, channels: int, size: int) -> torch.Tensor:
    # >>> SOLUTION
    recordings, numbers = stream.shape
    frames = numbers // (channels * size)
    split = stream.view(recordings, frames, size, channels)  # (recording, frame, moment, channel)
    moved = split.permute(0, 1, 3, 2)  # (recording, frame, channel, moment)
    return moved.reshape(recordings, frames, channels * size)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and memory for n numbers, all of it in the last step. Split and move are views.
# The twist: one axis is split into THREE, and their order in `view` is not free. It has to follow the block: the
#   channel changes at every number, the moment after every `channels` numbers, the frame after every channels * size.
# Two mistakes with the right shape:
#   * stream.view(recordings, frames, channels * size): right frames, but moment by moment, as the recorder wrote them;
#   * stream.view(recordings, frames, channels, size): right lengths, wrong names. The last axis then does not hold the
#     moments of one channel, but a mix of channels.
#   Both pass a test that looks only at shapes, and both are right when channels = 1 or size = 1.
# With channels = 1 or size = 1 the merge needs no copy, and `reshape` returns a view of `stream`. So whether the result
#   shares memory depends on the lengths. If a caller needs a tensor of its own, end with `.clone()`.
# <<< HIDE
