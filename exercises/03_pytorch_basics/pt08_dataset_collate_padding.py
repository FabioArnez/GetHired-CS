"""pt08 · Dataset, DataLoader and a Padding collate_fn  (medium · 25 min)

Skills: torch.utils.data.Dataset, DataLoader(collate_fn=...), padding masks    Similar: any NLP / trajectory pipeline
Why it matters: real data has variable length (sentences, robot trajectories, event
sequences). The default collate_fn can only stack equal-shaped tensors, so every sequence
model needs a padding collate_fn and a mask that downstream code respects. Interviewers use
this to check that you know how the data pipeline plugs into the training loop, and whether
you remember to exclude padding from pooling and losses.

Background
----------
A map-style Dataset implements __len__ and __getitem__(i) -> one sample. A DataLoader draws
indices (sequentially or shuffled), fetches `batch_size` samples and calls
collate_fn(list_of_samples) to turn them into one batch.

Problem
-------
  * `SequenceDataset(sequences, labels)`: sequences is a list of lists of token ids (lengths
    may differ, a sequence may be empty), labels a list of ints of the same length.
      - `len(ds)` = number of sequences.
      - `ds[i]` -> (tokens, label): tokens a 1-D int64 tensor of length len(sequences[i]),
        label a 0-dim int64 tensor. Out-of-range i raises IndexError.
  * `pad_collate(batch, pad_value=0) -> dict`: batch is a list of (tokens, label) samples.
    Return a dict with
      - "tokens":  int64 (B, T_max), each sequence left-aligned and right-padded with
                   pad_value, where T_max is the longest sequence IN THIS BATCH;
      - "lengths": int64 (B,), the true lengths;
      - "mask":    bool (B, T_max), True at real tokens, False at padding;
      - "labels":  int64 (B,).
    It must work as DataLoader(ds, batch_size=..., collate_fn=pad_collate).
  * `masked_mean_pool(h, mask) -> (B, D)`: h (B, T, D) float features, mask (B, T) bool.
    Mean over the real positions only; a row with no real position gives zeros.

Examples
--------
    ds = SequenceDataset([[5, 6, 7], [8], []], [1, 0, 1])
    ds[0]                         -> (tensor([5, 6, 7]), tensor(1))
    b = pad_collate([ds[0], ds[1]], pad_value=-1)
    b["tokens"]                   -> [[5, 6, 7], [8, -1, -1]]
    b["lengths"]                  -> [3, 1]
    b["mask"]                     -> [[True, True, True], [True, False, False]]
    b["labels"]                   -> [1, 0]

Aim for
-------
Build the mask with broadcasting (arange(T) vs lengths), not a loop. Name the dtype of
every returned tensor.
"""

from __future__ import annotations

import torch
from torch.utils.data import Dataset


class SequenceDataset(Dataset):
    def __init__(self, sequences: list[list[int]], labels: list[int]):
        # TODO: store the data
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def __getitem__(self, i: int) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError


def pad_collate(batch: list[tuple[torch.Tensor, torch.Tensor]], pad_value: int = 0) -> dict[str, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def masked_mean_pool(h: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
