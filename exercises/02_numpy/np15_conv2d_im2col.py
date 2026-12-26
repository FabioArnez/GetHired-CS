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


def im2col(x: np.ndarray, kh: int, kw: int, stride: int = 1, padding: int = 0) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def conv2d(
    x: np.ndarray, w: np.ndarray, b: np.ndarray | None = None, stride: int = 1, padding: int = 0
) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def max_pool2d(x: np.ndarray, kernel: int = 2, stride: int = 2) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
