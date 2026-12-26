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


def random_masking(
    x: torch.Tensor, keep_ratio: float, generator: torch.Generator | None = None
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def unshuffle(x_shuffled: torch.Tensor, ids_restore: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
