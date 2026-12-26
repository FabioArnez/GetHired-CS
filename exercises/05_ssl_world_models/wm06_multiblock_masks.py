"""wm06 · Multi-Block Mask Collator  (hard · 40 min)

Skills: 2-D index arithmetic, boolean masks, set difference, ragged -> stacked batches     Similar: I-JEPA, V-JEPA
Why it matters: I-JEPA and V-JEPA do not mask tokens at random: they predict several large
contiguous TARGET blocks from a CONTEXT block that has those targets cut out. Writing the
collator exercises careful index bookkeeping on a patch grid and the "ragged lists must be
stacked" problem that every data pipeline hits.

Problem
-------
The image is a grid of H x W patches; patch (r, c) has flat index r * W + c (row-major).

1. `block_size(scale, aspect, grid) -> (h, w)`: the block height and width for a block
   covering a fraction `scale` of the grid with aspect ratio h / w = `aspect`:
       n = int(H * W * scale)
       h = round(sqrt(n * aspect)),  w = round(sqrt(n / aspect))
   then clamp h to [1, H] and w to [1, W]. Return Python ints.
2. `multiblock_masks(batch_size, grid=(14, 14), n_pred=4, pred_scale=(0.15, 0.2),
   pred_aspect=(0.75, 1.5), ctx_scale=(0.85, 1.0), generator=None) -> (ctx_idx, tgt_idx)`:
   * Sample ONE target size per call: scale ~ U(pred_scale), aspect ~ U(pred_aspect),
     (ph, pw) = block_size(...). Sample ONE context size: scale ~ U(ctx_scale), aspect 1.0.
     (Sizes are shared by the whole batch, as in I-JEPA, so target blocks stack.)
   * For every sample independently: place n_pred target blocks of size (ph, pw) uniformly
     at random (top in [0, H - ph], left in [0, W - pw]; blocks may overlap each other), then
     place one context block of the context size, and remove from it every patch covered by
     any target block of that sample.
   * Indices of a block are its flat patch indices in ASCENDING order.
     tgt_idx: LongTensor (batch_size, n_pred, ph * pw).
     ctx_idx: LongTensor (batch_size, Nc): each sample's context indices (ascending) truncated
     to the FIRST Nc of them, where Nc = the smallest context size in the batch, so that the
     rows stack into one tensor.
   * Use `generator` for every random draw (torch.rand / torch.randint with generator=...).
   You may assume the context never ends up empty (true for the default ranges).

Examples
--------
    block_size(0.2, 1.0, (14, 14)) -> (6, 6)       # n = int(39.2) = 39, round(6.24) = 6
    block_size(0.2, 1.5, (14, 14)) -> (8, 5)       # round(sqrt(58.5)), round(sqrt(26))
    block_size(1.0, 3.0, (14, 14)) -> (14, 8)      # h = 24 clamped to 14
    a 2 x 3 block at top = 1, left = 2 on a 4 x 5 grid -> indices [7, 8, 9, 12, 13, 14]

Shapes
------
    ctx_idx (B, Nc), tgt_idx (B, n_pred, ph * pw); every index in [0, H * W)

Aim for
-------
Build each block as an (H, W) boolean mask, combine with | and & ~, then flatten + nonzero.
State the truncation rule out loud: it is a real design choice with a bias.
"""

from __future__ import annotations

import math

import torch


def block_size(scale: float, aspect: float, grid: tuple[int, int]) -> tuple[int, int]:
    # TODO: your code here
    raise NotImplementedError


def multiblock_masks(
    batch_size: int,
    grid: tuple[int, int] = (14, 14),
    n_pred: int = 4,
    pred_scale: tuple[float, float] = (0.15, 0.2),
    pred_aspect: tuple[float, float] = (0.75, 1.5),
    ctx_scale: tuple[float, float] = (0.85, 1.0),
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
