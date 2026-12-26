"""pt16 · Conv2d via unfold  (medium · 25 min)

Skills: im2col with F.unfold, convolution as a matrix multiply, output-size arithmetic, groups
Similar: "implement a convolution without nn.Conv2d"
Why it matters: explaining (and coding) a convolution as "extract patches, then one big
matmul" shows you understand what a conv layer computes, how its cost scales, and why
GPUs run it fast. The same patch view connects to ViT patch embeddings (pt02) and to
depthwise / grouped convolutions in efficient backbones used on robots and drones.

Background
----------
F.unfold(x, kernel_size, padding=..., stride=...) takes x (B, C, H, W) and returns every
kh x kw patch as a column: (B, C*kh*kw, L), with L = H_out * W_out patches in raster order
and each column ordered channel-first, (c, i, j) -> c*kh*kw + i*kw + j, exactly the order of
weight[o].reshape(-1) for a conv weight of shape (C_out, C, kh, kw).

    H_out = (H + 2*pad_h - kh) // stride_h + 1         (same for W)

Problem
-------
Implement `conv2d(x, weight, bias=None, stride=1, padding=0, groups=1)` matching
F.conv2d (cross-correlation, no kernel flip; no dilation):
  * x: (B, C_in, H, W); weight: (C_out, C_in // groups, kh, kw); bias: (C_out,) or None.
  * stride and padding: an int or an (h, w) pair (the helper `pair` is given). Zero padding.
  * Returns (B, C_out, H_out, W_out).
  * Use F.unfold + matmul + reshape. Do not call F.conv2d, nn.Conv2d or torch.conv*.
  * groups (do this last): input channels and output channels are split into `groups` equal
    consecutive blocks; output block g only sees input block g (groups == C_in is a
    "depthwise" convolution). C_in and C_out are divisible by groups.

Examples
--------
    x = torch.arange(16.0).view(1, 1, 4, 4);  w = torch.ones(1, 1, 2, 2)
    conv2d(x, w)             -> [[[[10., 14., 18.], [26., 30., 34.], [42., 46., 50.]]]]   (2x2 box sums)
    conv2d(x, w, stride=2)   -> [[[[10., 18.], [42., 50.]]]]
    conv2d(torch.randn(2, 3, 32, 32), torch.randn(8, 3, 3, 3), padding=1).shape   -> (2, 8, 32, 32)

Shapes
------
    cols = unfold(x)                        (B, C_in*kh*kw, L)
    W    = weight.view(C_out, C_in*kh*kw)   (C_out, K)
    out  = W @ cols                         (B, C_out, L) -> view (B, C_out, H_out, W_out)
    groups: cols -> (B, G, K_g, L), W -> (G, C_out/G, K_g), matmul broadcasts to (B, G, C_out/G, L)

Aim for
-------
No Python loops over positions or channels. State the cost: B * C_out * L * C_in*kh*kw / groups MACs.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def pair(v: int | tuple[int, int]) -> tuple[int, int]:
    """Given helper: 3 -> (3, 3); (2, 1) -> (2, 1)."""
    return (v, v) if isinstance(v, int) else (int(v[0]), int(v[1]))


def conv2d(
    x: torch.Tensor,
    weight: torch.Tensor,
    bias: torch.Tensor | None = None,
    stride: int | tuple[int, int] = 1,
    padding: int | tuple[int, int] = 0,
    groups: int = 1,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
