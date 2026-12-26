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

# >>> HIDE
HINTS = [
    "Window sums from prefix sums: with c = [0, x0, x0+x1, ...] (length n + 1), "
    "sum(x[i : i + w]) = c[i + w] - c[i].",
    "sliding_window_view(x, w) has shape (n - w + 1, w) and shares memory with x; "
    "a basic slice [::stride] of it is still a view.",
    "corr1d: xp = np.pad(x, padding); windows(xp, K, stride) @ k. conv1d: flip the kernel, "
    "corr1d(x, k[::-1]).",
]
# <<< HIDE


def moving_average(x: np.ndarray, w: int) -> np.ndarray:
    # >>> SOLUTION
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)])  # c[i] = x[0] + ... + x[i-1]
    return (c[w:] - c[:-w]) / w  # window sums c[i + w] - c[i], i = 0 .. n - w
    # <<< SOLUTION


def windows(x: np.ndarray, w: int, stride: int = 1) -> np.ndarray:
    # >>> SOLUTION
    # (n - w + 1, w) view built by changing strides: no data is copied. It is read-only,
    # because rows overlap: writing to one entry would change several windows.
    return np.lib.stride_tricks.sliding_window_view(x, w)[::stride]
    # <<< SOLUTION


def corr1d(x: np.ndarray, k: np.ndarray, stride: int = 1, padding: int = 0) -> np.ndarray:
    # >>> SOLUTION
    xp = np.pad(x, padding) if padding > 0 else x  # zeros on both sides
    return windows(xp, len(k), stride) @ k  # (L, K) @ (K,) -> (L,)
    # <<< SOLUTION


def conv1d(x: np.ndarray, k: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    return corr1d(x, k[::-1])  # convolution = cross-correlation with the flipped kernel
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Output length: a window of size K fits in n + 2p positions starting at 0, s, 2s, ...,
#   up to n + 2p - K, hence L = (n + 2p - K) // s + 1. "same" padding for stride 1 and odd K is
#   p = (K - 1) // 2. With dilation d the effective kernel size is d (K - 1) + 1.
# Complexity: moving_average O(n) time; corr1d O(L K) time, and the windows view costs O(1)
#   memory (only the output is allocated). A naive loop over positions is the same O(L K)
#   arithmetic but ~100x slower in Python.
# Pitfalls:
#   * Prefix sums lose precision for long signals with a large mean (c grows like n * mean,
#     and c[i + w] - c[i] subtracts two large numbers). Fixes: subtract the mean first, use
#     float64, or recompute c periodically.
#   * Integer input: np.cumsum of int8/int16 can overflow silently, and integer division
#     truncates; compute the cumsum in float64.
#   * sliding_window_view returns a read-only view; fancy indexing with an index matrix
#     (x[np.arange(L)[:, None] * s + np.arange(w)]) gives the same numbers but COPIES
#     L * w values. np.shares_memory(a, b) tells you which one you have.
#   * np.lib.stride_tricks.as_strided can build the same view but does no bounds checking:
#     a wrong stride reads arbitrary memory. Prefer sliding_window_view.
# Follow-ups:
#   * 2-D / multi-channel: the same trick gives im2col (np15), and conv becomes one matmul of
#     shape (B * L, C_in * K) @ (C_in * K, C_out).
#   * Why do DL libraries skip the flip? The kernel is learned, so flipped or not is just a
#     reparametrization; cross-correlation avoids an extra operation.
#   * Long kernels: FFT convolution costs O(n log n) instead of O(n K).
#   * Causal convolution (WaveNet, TCNs, state-space models): pad K - 1 zeros on the LEFT only,
#     so out[t] depends on x[:t + 1].
#   * Exponential moving average (a "kernel" of infinite length) is a recursion, not a window:
#     a Python loop or scipy.signal.lfilter.
# Related: np15 (im2col for 2-D conv), np05 (einsum).
# <<< HIDE
