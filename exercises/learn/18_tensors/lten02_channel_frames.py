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


def channel_frames(stream: torch.Tensor, channels: int, size: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
