"""pt02 · Reshape Gymnastics: Heads and Patches  (medium · 20 min)

Skills: view / permute / reshape, index bookkeeping                Similar: ViT / MAE patchify, MHA heads
Why it matters: splitting channels into attention heads and images into patch tokens are the
two reshapes every transformer or JEPA/world-model codebase contains. Getting the axis order
wrong does not crash: it silently scrambles pixels. Interviewers watch whether you can state
exactly which input element lands where.

Problem
-------
Implement four pure-reshape functions (no arithmetic, no Python loops):

  * `split_heads(x, n_heads)`: x (B, T, D) -> (B, H, T, Dh) with H = n_heads, Dh = D // H.
    Head h owns channels [h*Dh, (h+1)*Dh):   out[b, h, t, d] = x[b, t, h*Dh + d].
    Raise (ValueError or AssertionError) if D is not divisible by n_heads.
  * `merge_heads(x)`: (B, H, T, Dh) -> (B, T, H*Dh), the exact inverse of split_heads.
    It must work on the (non-contiguous) output of split_heads.
  * `patchify(x, patch_size)`: images x (B, C, H, W) -> patch tokens (B, N, P*P*C), with
    P = patch_size, a grid of (H/P) x (W/P) patches and N = (H/P) * (W/P).
      - Patches are numbered in raster order: patch n = r * (W/P) + c for grid row r, column c.
      - Inside a patch, features are ordered channel-LAST, (i, j, ch) with i the row and j the
        column inside the patch:
            out[b, r*(W/P) + c, (i*P + j)*C + ch] = x[b, ch, r*P + i, c*P + j]
        (the order used by MAE; note that F.unfold uses channel-first (ch, i, j) instead).
    Raise (ValueError or AssertionError) if H or W is not divisible by P.
  * `unpatchify(patches, patch_size, height, width)`: (B, N, P*P*C) -> (B, C, height, width),
    the exact inverse of patchify (C is inferred from the last dimension).

Examples
--------
    x = torch.arange(16).view(1, 1, 4, 4)
    patchify(x, 2)  ->  [[[ 0,  1,  4,  5],     # top-left patch, pixels row by row
                          [ 2,  3,  6,  7],     # top-right
                          [ 8,  9, 12, 13],     # bottom-left
                          [10, 11, 14, 15]]]    # bottom-right

    x = torch.arange(8).view(1, 2, 2, 2)        # C = 2 channels: 0..3 and 4..7
    patchify(x, 2)  ->  [[[0, 4, 1, 5, 2, 6, 3, 7]]]   # channel-last: (pixel 0: ch0, ch1), (pixel 1: ...)

    split_heads(torch.randn(2, 5, 12), 3).shape   -> (2, 3, 5, 4)

Shapes
------
    split:   (B, T, D) -view-> (B, T, H, Dh) -transpose(1, 2)-> (B, H, T, Dh)
    patchify: (B, C, H, W) -view-> (B, C, H/P, P, W/P, P) -permute-> ... -reshape-> (B, N, P*P*C)

Aim for
-------
One view, one permute/transpose and one reshape per function. Write the intermediate shape
as a comment on every line, and name the axes out loud as you permute them.
"""

from __future__ import annotations

import torch


def split_heads(x: torch.Tensor, n_heads: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def merge_heads(x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def patchify(x: torch.Tensor, patch_size: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def unpatchify(patches: torch.Tensor, patch_size: int, height: int, width: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
