"""np06 · Sliding Windows and 1-D Convolution  (medium · 20 min)

Skills: cumsum tricks, stride tricks (views), output-length arithmetic     Similar: np.convolve, F.conv1d
Why it matters: moving averages, framing a signal (audio, IMU, time series) and the conv layer
itself are all "sliding window" computations. Interviewers check the O(n) cumsum trick, the
(n + 2p - K) // s + 1 formula, and whether you know that deep-learning "convolution" is
actually cross-correlation.

Problem
-------
x is a 1-D signal of length n, k a 1-D kernel of length K (1 <= K <= n). Implement

    moving_average(x, w) -> (n - w + 1,) float
        Mean of every length-w window, out[i] = mean(x[i : i + w]), in O(n) with np.cumsum
        (not by summing each window). 1 <= w <= n.

    windows(x, w, stride=1) -> (L, w) with L = (n - w) // stride + 1
        Row i is x[i * stride : i * stride + w]. Return a VIEW of x, not a copy: use
        np.lib.stride_tricks.sliding_window_view.

    corr1d(x, k, stride=1, padding=0) -> (L,) with L = (n + 2 * padding - K) // stride + 1
        Pad x with `padding` zeros on both sides (call it xp), then
        out[i] = sum_j xp[i * stride + j] * k[j].
        This is cross-correlation, which is what torch.nn.functional.conv1d computes.

    conv1d(x, k) -> (n - K + 1,)
        True convolution in "valid" mode, out[i] = sum_j x[i + K - 1 - j] * k[j], equal to
        np.convolve(x, k, mode="valid"). Write it with corr1d (hint: the kernel is flipped).

Examples
--------
    x = np.array([1., 2., 3., 4., 5.])
    moving_average(x, 2)                       -> [1.5, 2.5, 3.5, 4.5]
    windows(x, 3, stride=2)                    -> [[1., 2., 3.], [3., 4., 5.]]
    corr1d(x, np.array([1., 0., -1.]))         -> [-2., -2., -2.]
    corr1d(x, np.array([1., 1.]), stride=2, padding=1)  -> [1., 5., 9.]
    conv1d(x, np.array([1., 0., -1.]))         -> [2., 2., 2.]

Aim for
-------
No Python loops. moving_average O(n); corr1d = windows(...) @ k, i.e. O(L K) work and no
copy of the windows.
"""

from __future__ import annotations

import numpy as np


def moving_average(x: np.ndarray, w: int) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def windows(x: np.ndarray, w: int, stride: int = 1) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def corr1d(x: np.ndarray, k: np.ndarray, stride: int = 1, padding: int = 0) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def conv1d(x: np.ndarray, k: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
