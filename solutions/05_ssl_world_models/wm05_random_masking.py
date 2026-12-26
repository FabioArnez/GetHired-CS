"""wm05 · Random Token Masking with argsort and gather  (medium · 25 min)

Skills: per-sample random permutations, argsort, torch.gather, inverse permutations    Similar: MAE, I-JEPA, V-JEPA
Why it matters: every masked-modelling pipeline (MAE, the JEPA family) starts by dropping a
random subset of tokens per sample, processing only the kept ones, and later putting tokens
back in their original positions. Doing it batched, without a loop over samples, is a
standard indexing drill - and the argsort trick is worth knowing by heart.

Problem
-------
1. `random_masking(x, keep_ratio, generator=None) -> (x_kept, mask, ids_restore)`
   * x: (B, N, D) tokens. n_keep = int(N * keep_ratio).
   * Draw noise = torch.rand(B, N, generator=generator); ids_shuffle = argsort(noise, dim=1)
     is an independent random permutation per sample. Keep the tokens at the first n_keep
     entries of ids_shuffle, in that order: x_kept (B, n_keep, D).
   * ids_restore (B, N) is the inverse permutation of ids_shuffle
     (ids_shuffle[b, ids_restore[b, i]] == i).
   * mask (B, N) float in ORIGINAL token order: 0.0 = kept, 1.0 = removed.
2. `unshuffle(x_shuffled, ids_restore) -> (B, N, D)`: x_shuffled holds N tokens per sample in
   shuffled order (e.g. torch.cat([x_kept, mask_tokens], dim=1), kept tokens first); return
   them in original order: out[b, i] = x_shuffled[b, ids_restore[b, i]].

Examples
--------
    x = torch.arange(6.).view(1, 6, 1); suppose ids_shuffle = [[4, 1, 5, 0, 2, 3]], keep 0.5
    x_kept      = [[[4.], [1.], [5.]]]
    ids_restore = [[3, 1, 4, 5, 0, 2]]
    mask        = [[1., 0., 1., 1., 0., 0.]]      (tokens 1, 4, 5 kept)
    unshuffle(torch.cat([x_kept, zeros(1, 3, 1)], 1), ids_restore)
                -> [[[0.], [1.], [0.], [0.], [4.], [5.]]]

Shapes
------
    x (B, N, D), noise (B, N) -> ids_shuffle, ids_restore (B, N) -> x_kept (B, n_keep, D), mask (B, N)

Aim for
-------
No Python loops over the batch. torch.gather with an index expanded to (B, n_keep, D).
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "argsort of i.i.d. uniform noise is a uniformly random permutation, one per row: that is how you "
    "shuffle every sample differently in one call.",
    "ids_restore = torch.argsort(ids_shuffle, dim=1) inverts the permutation. To gather tokens, expand the "
    "(B, n) index to (B, n, D): idx.unsqueeze(-1).expand(-1, -1, D).",
    "mask: start with ones (B, N), set mask[:, :n_keep] = 0 (this is in SHUFFLED order), then bring it to "
    "original order with torch.gather(mask, 1, ids_restore). unshuffle is the same gather with ids_restore.",
]
# <<< HIDE


def random_masking(
    x: torch.Tensor, keep_ratio: float, generator: torch.Generator | None = None
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    B, N, D = x.shape
    n_keep = int(N * keep_ratio)
    noise = torch.rand(B, N, generator=generator, device=x.device)
    ids_shuffle = torch.argsort(noise, dim=1)  # (B, N): a random permutation per sample
    ids_restore = torch.argsort(ids_shuffle, dim=1)  # inverse permutation

    ids_keep = ids_shuffle[:, :n_keep]  # (B, n_keep)
    x_kept = torch.gather(x, 1, ids_keep.unsqueeze(-1).expand(-1, -1, D))

    mask = torch.ones(B, N, device=x.device, dtype=x.dtype)
    mask[:, :n_keep] = 0.0  # shuffled order: the first n_keep are kept
    mask = torch.gather(mask, 1, ids_restore)  # back to original token order
    return x_kept, mask, ids_restore
    # <<< SOLUTION


def unshuffle(x_shuffled: torch.Tensor, ids_restore: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    D = x_shuffled.shape[-1]
    return torch.gather(x_shuffled, 1, ids_restore.unsqueeze(-1).expand(-1, -1, D))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(B N log N) for the two argsorts, O(B N D) for the gathers. The inverse permutation
#   can also be built in O(B N) with a scatter:
#       ids_restore = torch.empty_like(ids_shuffle).scatter_(1, ids_shuffle, torch.arange(N).expand(B, N))
# * Why a fixed n_keep per sample: the kept tokens then form a dense (B, n_keep, D) tensor that
#   the encoder processes without padding; a variable count needs padding + attention masks.
#   Processing only kept tokens is where MAE / JEPA save compute (75-90% of tokens dropped).
# * The gather contract: out[b, i, d] = x[b, idx[b, i, d], d]. The index must have the same
#   number of dims as x; expand (a view, no copy) is enough since gather only reads it.
# * Pitfalls: torch.randperm per sample in a loop (correct but slow); x[:, ids_keep] (advanced
#   indexing with a (B, n) index on dim 1 gives (B, B, n, D) - wrong); building the mask in
#   shuffled order and forgetting to unshuffle it; mixing up ids_shuffle and ids_restore.
# * JEPA variants: I-JEPA / V-JEPA use structured masks instead - contiguous blocks (wm06), and
#   in video "tubes" (the same spatial mask repeated over time) so the predictor cannot copy
#   a token from the neighbouring frame. MAE's reconstruction loss is computed only on
#   removed tokens: (loss_per_token * mask).sum() / mask.sum().
# * Follow-ups: "How do you give the encoder positional information after dropping tokens?"
#   (add positional embeddings BEFORE masking, or gather the pos-embeddings with the same index);
#   "How to make the mask identical across data-parallel ranks?" (you usually do not want that;
#   seed per rank); "Complexity if N = 16k video tokens?" (argsort is still cheap next to attention).
# <<< HIDE
