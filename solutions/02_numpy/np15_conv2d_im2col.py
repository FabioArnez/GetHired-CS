"""np15 · Conv2d via im2col, and Max Pooling  (hard · 40 min)

Skills: padding, strided slicing, reshape/transpose, conv as one matmul    Similar: CS231n assignment 2
Why it matters: "implement a convolution in NumPy" tests whether you can hold four axes in your
head and whether you know how real libraries do it (lower the conv to one big GEMM). Vision
encoders for world models and robot perception still start with conv stems or patchify convs.

Problem
-------
Tensors are NCHW: x (N, C, H, W), weights w (F, C, KH, KW), bias b (F,) or None. Like PyTorch,
"convolution" means cross-correlation (the kernel is not flipped):

    out[n, f, i, j] = b[f] + sum_{c, u, v} w[f, c, u, v] * xp[n, c, i*stride + u, j*stride + v]

where xp is x zero-padded by `padding` pixels on each side of H and W. Output sizes:
OH = (H + 2*padding - KH) // stride + 1, and likewise OW.

Implement:

  * im2col(x, kh, kw, stride=1, padding=0) -> cols (N, OH, OW, C*KH*KW)
        cols[n, i, j] is the receptive field of output pixel (i, j), flattened in (c, u, v)
        order, i.e. xp[n, :, i*stride : i*stride+kh, j*stride : j*stride+kw].ravel().
  * conv2d(x, w, b=None, stride=1, padding=0) -> (N, F, OH, OW)
        im2col followed by a single matrix multiplication with w.reshape(F, -1).
  * max_pool2d(x, kernel=2, stride=2) -> (N, C, OH, OW)
        max over each kernel x kernel window, no padding, OH = (H - kernel) // stride + 1
        (leftover rows/columns are dropped, as in PyTorch). The default is the classic 2x2 / 2.

Examples
--------
    x = np.arange(16.0).reshape(1, 1, 4, 4)
    max_pool2d(x)                                   -> [[[[5, 7], [13, 15]]]]
    conv2d(x, np.ones((1, 1, 2, 2)), stride=2)      -> [[[[10, 18], [42, 50]]]]
    im2col(x, 2, 2, stride=2)[0, 0, 0]              -> [0, 1, 4, 5]

Shapes
------
    x (N, C, H, W) -> pad -> xp (N, C, H+2P, W+2P) -> cols (N, OH, OW, C*KH*KW)
    cols @ w.reshape(F, -1).T -> (N, OH, OW, F) -> transpose -> (N, F, OH, OW)

Aim for
-------
No Python loops over output pixels or batch items. A loop over the KH*KW kernel offsets is fine
(each iteration is one big strided slice).
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Pad once with np.pad(x, ((0, 0), (0, 0), (P, P), (P, P))). Then, for a fixed kernel offset (u, v), "
    "the pixels that meet w[:, :, u, v] across ALL output positions form one strided slice: "
    "xp[:, :, u : u + stride*(OH-1) + 1 : stride, v : v + stride*(OW-1) + 1 : stride], shape (N, C, OH, OW).",
    "Fill an array of shape (N, C, KH, KW, OH, OW) with those slices (a double loop over u, v), then "
    "transpose to (N, OH, OW, C, KH, KW) and reshape to (N, OH, OW, C*KH*KW). The (c, u, v) order then "
    "matches w.reshape(F, -1).",
    "conv2d: cols @ w.reshape(F, -1).T gives (N, OH, OW, F); add b, then .transpose(0, 3, 1, 2).",
    "max_pool2d: same slicing trick. Start from the slice for offset (0, 0) and take np.maximum with "
    "the slice of every other offset. Do not start from zeros (inputs can be negative).",
]
# <<< HIDE


def im2col(x: np.ndarray, kh: int, kw: int, stride: int = 1, padding: int = 0) -> np.ndarray:
    # >>> SOLUTION
    N, C, H, W = x.shape
    xp = np.pad(x, ((0, 0), (0, 0), (padding, padding), (padding, padding)))
    OH = (H + 2 * padding - kh) // stride + 1
    OW = (W + 2 * padding - kw) // stride + 1

    cols = np.empty((N, C, kh, kw, OH, OW), dtype=x.dtype)
    for u in range(kh):  # loop over kernel offsets only: KH*KW big vectorized copies
        for v in range(kw):
            cols[:, :, u, v] = xp[:, :, u : u + stride * (OH - 1) + 1 : stride, v : v + stride * (OW - 1) + 1 : stride]
    # (N, C, KH, KW, OH, OW) -> (N, OH, OW, C, KH, KW) -> flatten the receptive field in (c, u, v) order.
    return cols.transpose(0, 4, 5, 1, 2, 3).reshape(N, OH, OW, C * kh * kw)
    # <<< SOLUTION


def conv2d(
    x: np.ndarray, w: np.ndarray, b: np.ndarray | None = None, stride: int = 1, padding: int = 0
) -> np.ndarray:
    # >>> SOLUTION
    F, C, KH, KW = w.shape
    assert x.shape[1] == C, f"x has {x.shape[1]} channels, w expects {C}"
    cols = im2col(x, KH, KW, stride, padding)  # (N, OH, OW, C*KH*KW)
    out = cols @ w.reshape(F, -1).T  # one GEMM: (N*OH*OW, CKK) @ (CKK, F)
    if b is not None:
        out = out + b  # broadcasts over the last (F) axis
    return out.transpose(0, 3, 1, 2)  # NHWC -> NCHW
    # <<< SOLUTION


def max_pool2d(x: np.ndarray, kernel: int = 2, stride: int = 2) -> np.ndarray:
    # >>> SOLUTION
    N, C, H, W = x.shape
    OH = (H - kernel) // stride + 1
    OW = (W - kernel) // stride + 1
    out = None
    for u in range(kernel):
        for v in range(kernel):
            window = x[:, :, u : u + stride * (OH - 1) + 1 : stride, v : v + stride * (OW - 1) + 1 : stride]
            out = window.copy() if out is None else np.maximum(out, window)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: the GEMM is O(N * OH * OW * F * C * KH * KW) FLOPs -- the same as the naive 7-loop conv,
#   but executed by an optimized BLAS. The price is memory: cols holds KH*KW copies of the input
#   (9x for a 3x3 kernel). That blow-up is why cuDNN also has implicit-GEMM, Winograd and FFT paths.
# * Alternative im2col without the offset loop: np.lib.stride_tricks.sliding_window_view(xp, (kh, kw),
#   axis=(2, 3))[:, :, ::stride, ::stride] gives a (N, C, OH, OW, KH, KW) view with zero copies;
#   the final reshape copies. Say this out loud as the "zero-copy strided view" trick.
# * Max pooling 2x2 / stride 2 with even H, W is a pure reshape:
#   x.reshape(N, C, H // 2, 2, W // 2, 2).max(axis=(3, 5)).
# * Common bugs: forgetting the stride in the slice stop (off-by-one output size); reshaping
#   (N, C, OH, OW, ...) directly without the transpose (mixes channels and pixels -- shapes still
#   match, values are wrong); flipping the kernel (that is mathematical convolution, not what deep
#   learning libraries compute); initializing max-pool with zeros.
# Follow-ups
#   - "Backward of conv2d?": dW = dout_mat.T @ cols (reshape back to (F, C, KH, KW)); db = dout summed
#     over (N, OH, OW); dcols = dout_mat @ W_mat, then col2im scatter-ADDS each column back to its
#     receptive field (overlapping windows accumulate: np.add.at, or the same offset loop with +=).
#   - "Backward of max-pool?": route dout to the argmax of each window (a mask), zero elsewhere.
#   - "Receptive field / parameter count?": params = F*C*KH*KW + F; a 1x1 conv is a per-pixel linear
#     layer over channels; a ViT patch embedding is a conv with kernel = stride = patch size.
#   - "Depthwise / grouped conv?": split channels into groups and run independent convs (MobileNet).
# Related: np17 (attention), np16 (detection post-processing).
# <<< HIDE
