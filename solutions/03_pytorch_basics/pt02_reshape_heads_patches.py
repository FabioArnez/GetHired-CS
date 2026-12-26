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

# >>> HIDE
HINTS = [
    "split_heads: x.view(B, T, H, Dh) keeps memory order (channel h*Dh + d becomes [h, d]); then move H "
    "in front of T with .transpose(1, 2).",
    "merge_heads: undo it with .transpose(1, 2) and then .reshape(B, T, H * Dh). view fails here because "
    "the transposed tensor is not contiguous.",
    "patchify: split both spatial axes, x.view(B, C, H//P, P, W//P, P), whose axes are (b, ch, r, i, c, j). "
    "The target order is (b, r, c, i, j, ch): permute(0, 2, 4, 3, 5, 1), then reshape(B, N, P*P*C).",
    "unpatchify: view(B, H//P, W//P, P, P, C) gives axes (b, r, c, i, j, ch); the image wants "
    "(b, ch, r, i, c, j): permute(0, 5, 1, 3, 2, 4), then reshape(B, C, H, W).",
]
# <<< HIDE


def split_heads(x: torch.Tensor, n_heads: int) -> torch.Tensor:
    # >>> SOLUTION
    B, T, D = x.shape
    if D % n_heads != 0:
        raise ValueError(f"D={D} is not divisible by n_heads={n_heads}")
    Dh = D // n_heads
    return x.view(B, T, n_heads, Dh).transpose(1, 2)  # (B, T, H, Dh) -> (B, H, T, Dh)
    # <<< SOLUTION


def merge_heads(x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    B, H, T, Dh = x.shape
    # transpose makes it non-contiguous: reshape copies, view would raise
    return x.transpose(1, 2).reshape(B, T, H * Dh)
    # <<< SOLUTION


def patchify(x: torch.Tensor, patch_size: int) -> torch.Tensor:
    # >>> SOLUTION
    B, C, H, W = x.shape
    P = patch_size
    if H % P != 0 or W % P != 0:
        raise ValueError(f"image size ({H}, {W}) is not divisible by patch_size={P}")
    h, w = H // P, W // P
    x = x.reshape(B, C, h, P, w, P)  # axes (b, ch, r, i, c, j); a view if x is contiguous
    x = x.permute(0, 2, 4, 3, 5, 1)  # axes (b, r, c, i, j, ch)
    return x.reshape(B, h * w, P * P * C)  # (r, c) -> patch index, (i, j, ch) -> feature index
    # <<< SOLUTION


def unpatchify(patches: torch.Tensor, patch_size: int, height: int, width: int) -> torch.Tensor:
    # >>> SOLUTION
    B, N, F = patches.shape
    P = patch_size
    h, w = height // P, width // P
    C = F // (P * P)
    assert h * w == N and C * P * P == F and h * P == height and w * P == width, "inconsistent sizes"
    x = patches.reshape(B, h, w, P, P, C)  # axes (b, r, c, i, j, ch)
    x = x.permute(0, 5, 1, 3, 2, 4)  # axes (b, ch, r, i, c, j)
    return x.reshape(B, C, height, width)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The rule behind every one of these: view/reshape only regroups CONSECUTIVE axes in memory
#   order. To split D into (H, Dh) the split must be a view of adjacent axes (H major, Dh minor);
#   to change which axis is outer you need permute/transpose. So: view to split, permute to
#   reorder, reshape to merge.
# * The classic silent bug: x.view(B, H, T, Dh) directly on a (B, T, D) tensor. The shape is
#   right, no error is raised, but "head" h now holds a mix of time steps. The test against a
#   loop reference catches it; in real code only a numerical comparison would.
# * Cost: split_heads is free (a view). merge_heads copies once (B*T*D elements). patchify and
#   unpatchify copy once. Everything is O(numel) memory traffic.
# * F.unfold(x, P, stride=P) gives (B, C*P*P, N) with channel-FIRST features (ch, i, j):
#   patchify(x) == unfold(x).view(B, C, P*P, N).permute(0, 3, 2, 1).reshape(B, N, P*P*C).
#   A ViT "patch embedding" is usually nn.Conv2d(C, D, kernel_size=P, stride=P), which is
#   exactly patchify followed by a Linear (see pt16).
# * einops makes intent explicit: rearrange(x, "b c (h p) (w q) -> b (h w) (p q c)", p=P, q=P).
#   Worth mentioning; many labs use it. In an interview, write the view/permute version.
# * Follow-ups: "grouped-query attention: how do you repeat K/V heads?" -> x[:, :, None]
#   .expand(B, Hkv, G, T, Dh).reshape(B, Hkv*G, T, Dh) (ar08). "Masked autoencoding:
#   drop 75% of patch tokens" -> gather with a random permutation (pt03's gather).
# * Related: ar02 (multi-head attention), pt16 (conv via unfold).
# <<< HIDE
