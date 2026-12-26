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

# >>> HIDE
HINTS = [
    "Work with (H, W) boolean masks: m = torch.zeros(H, W, dtype=torch.bool); m[top:top+h, left:left+w] = True. "
    "m.flatten().nonzero().squeeze(1) gives the ascending flat indices.",
    "Per sample: covered = OR of the n_pred target masks; context = context_block & ~covered. "
    "Draw sizes once per call (before the loop over samples) and positions inside the loop.",
    "Collect the per-sample context index tensors in a list, n_ctx = min(len(c) for c in ctxs), then "
    "torch.stack([c[:n_ctx] for c in ctxs]). Targets all have ph * pw indices, so they stack directly.",
]
# <<< HIDE


def block_size(scale: float, aspect: float, grid: tuple[int, int]) -> tuple[int, int]:
    # >>> SOLUTION
    H, W = grid
    n = int(H * W * scale)  # number of patches the block should cover
    h = int(round(math.sqrt(n * aspect)))  # h * w ~ n and h / w ~ aspect
    w = int(round(math.sqrt(n / aspect)))
    return min(max(h, 1), H), min(max(w, 1), W)
    # <<< SOLUTION


def multiblock_masks(
    batch_size: int,
    grid: tuple[int, int] = (14, 14),
    n_pred: int = 4,
    pred_scale: tuple[float, float] = (0.15, 0.2),
    pred_aspect: tuple[float, float] = (0.75, 1.5),
    ctx_scale: tuple[float, float] = (0.85, 1.0),
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    H, W = grid
    g = generator

    def uniform(lo: float, hi: float) -> float:
        return lo + (hi - lo) * torch.rand(1, generator=g).item()

    def random_block(h: int, w: int) -> torch.Tensor:
        top = int(torch.randint(0, H - h + 1, (1,), generator=g))
        left = int(torch.randint(0, W - w + 1, (1,), generator=g))
        mask = torch.zeros(H, W, dtype=torch.bool)
        mask[top : top + h, left : left + w] = True
        return mask

    # One size per call for targets and one for the context (shared across the batch).
    ph, pw = block_size(uniform(*pred_scale), uniform(*pred_aspect), grid)
    ch, cw = block_size(uniform(*ctx_scale), 1.0, grid)

    ctx_list, tgt_list = [], []
    for _ in range(batch_size):
        covered = torch.zeros(H, W, dtype=torch.bool)
        blocks = []
        for _ in range(n_pred):
            tgt = random_block(ph, pw)
            covered |= tgt
            blocks.append(tgt.flatten().nonzero().squeeze(1))  # ascending flat indices
        ctx = random_block(ch, cw) & ~covered  # the context never sees a target patch
        ctx_list.append(ctx.flatten().nonzero().squeeze(1))
        tgt_list.append(torch.stack(blocks))  # (n_pred, ph * pw)

    # Ragged -> dense: keep the first n_ctx context indices of every sample.
    n_ctx = min(len(c) for c in ctx_list)
    ctx_idx = torch.stack([c[:n_ctx] for c in ctx_list])  # (B, n_ctx)
    tgt_idx = torch.stack(tgt_list)  # (B, n_pred, ph * pw)
    return ctx_idx, tgt_idx
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(B * (n_pred + 1) * H * W) - negligible next to the model; it runs in the data
#   loader workers (a collate_fn), which is why it is plain CPU torch.
# * The design (I-JEPA): targets are large enough (15-20% each) to be semantic, and there are
#   several; the context is one big block (85-100%) with the targets cut out, so the predictor
#   must infer the content of missing regions from surrounding context - not copy pixels.
#   Sharing the block sizes across the batch makes every target the same size, so targets
#   stack without truncation; only the context is ragged.
# * Truncation bias: keeping the first Nc indices (ascending) drops the bottom-right patches of
#   the larger contexts. It is simple and what the I-JEPA collator does; alternatives are a
#   random subset of Nc indices, or padding + an attention mask (more compute, no bias).
# * Robustness: the I-JEPA collator also enforces a minimum number of context patches
#   (min_keep) by resampling a block if too few remain. Here the default ranges guarantee a
#   non-empty context, but only just: the context block has >= 169 patches and four targets
#   cover at most 4 * 42 = 168 (rounding can make a "39-patch" block 7 x 6).
# * V-JEPA extends this to video: the same 2-D blocks are repeated over time ("tubes"), so the
#   predictor cannot copy the answer from a neighbouring frame; context and targets are then
#   index sets over (t, r, c) tokens.
# * Pitfalls: row/column swaps in the flat index (it is r * W + c); off-by-one in randint's
#   exclusive upper bound (use H - h + 1); forgetting to remove the targets from the context;
#   drawing sizes per sample (targets no longer stack); using the global RNG instead of the
#   generator (non-reproducible workers).
# * Follow-ups: "How do you use these indices?" -> gather tokens: x.gather(1, idx[..., None].expand(-1, -1, D))
#   for the context encoder, and the predictor gets mask tokens + positional embeddings at the
#   target indices (wm07). "Why not random tokens as in MAE (wm05)?" -> scattered masks are too
#   easy to inpaint from neighbours, so representations become less semantic.
# <<< HIDE
