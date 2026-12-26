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

# >>> HIDE
HINTS = [
    "SequenceDataset: store the lists in __init__; __getitem__ returns (torch.tensor(seq, dtype=torch.long), "
    "torch.tensor(label, dtype=torch.long)). Indexing a Python list already raises IndexError.",
    "pad_collate: seqs, labels = zip(*batch); lengths = torch.tensor([len(s) for s in seqs]); tokens = "
    "torch.full((B, T_max), pad_value, dtype=torch.long) and copy each sequence into tokens[i, :len(s)] "
    "(or use torch.nn.utils.rnn.pad_sequence(seqs, batch_first=True, padding_value=pad_value)).",
    "mask = torch.arange(T_max)[None, :] < lengths[:, None]  (broadcast (1, T) against (B, 1)).",
    "masked_mean_pool: m = mask.unsqueeze(-1).to(h.dtype); (h * m).sum(1) / m.sum(1).clamp(min=1).",
]
# <<< HIDE


class SequenceDataset(Dataset):
    def __init__(self, sequences: list[list[int]], labels: list[int]):
        # >>> SOLUTION
        if len(sequences) != len(labels):
            raise ValueError("sequences and labels must have the same length")
        self.sequences = sequences
        self.labels = labels
        # === STUB
        # # TODO: store the data
        # raise NotImplementedError
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        return len(self.sequences)
        # <<< SOLUTION

    def __getitem__(self, i: int) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        # torch.tensor([]) would be float32: always pass dtype for token ids
        tokens = torch.tensor(self.sequences[i], dtype=torch.long)
        return tokens, torch.tensor(self.labels[i], dtype=torch.long)
        # <<< SOLUTION


def pad_collate(batch: list[tuple[torch.Tensor, torch.Tensor]], pad_value: int = 0) -> dict[str, torch.Tensor]:
    # >>> SOLUTION
    seqs, labels = zip(*batch)
    lengths = torch.tensor([len(s) for s in seqs], dtype=torch.long)  # (B,)
    B, T = len(seqs), int(lengths.max()) if len(seqs) else 0
    tokens = torch.full((B, T), pad_value, dtype=torch.long)
    for i, s in enumerate(seqs):  # a loop over the batch is fine: B is small, copies are vectorised
        tokens[i, : len(s)] = s
    mask = torch.arange(T)[None, :] < lengths[:, None]  # (1, T) vs (B, 1) -> (B, T) bool
    return {"tokens": tokens, "lengths": lengths, "mask": mask, "labels": torch.stack(labels)}
    # <<< SOLUTION


def masked_mean_pool(h: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    w = mask.unsqueeze(-1).to(h.dtype)  # (B, T, 1): 1 at real tokens, 0 at padding
    return (h * w).sum(dim=1) / w.sum(dim=1).clamp(min=1.0)  # empty rows: 0 / 1 = 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why a custom collate_fn: default_collate calls torch.stack, which fails on different
#   lengths ("stack expects each tensor to be equal size"). Padding per batch (not to a global
#   maximum) keeps tensors as small as possible.
# * Reduce padding further by bucketing: sort indices by length in chunks and batch
#   neighbours together (a custom Sampler / batch_sampler). Transformers can instead pack
#   several sequences into one row with a block-diagonal attention mask.
# * Using the mask downstream:
#     - attention: mask out padded KEYS (True = may attend, as in ar02) -> key_mask[:, None, None, :];
#     - losses: F.cross_entropy(..., ignore_index=pad_id) or multiply per-token losses by the
#       mask and divide by mask.sum() (pt12);
#     - pooling: masked_mean_pool, or take h[torch.arange(B), lengths - 1] for "last real token";
#     - RNNs: nn.utils.rnn.pack_padded_sequence(x, lengths.cpu(), batch_first=True,
#       enforce_sorted=False).
# * Left vs right padding: decoder-only LLM generation uses LEFT padding so that the last
#   position of every row is a real token; training usually pads on the right.
# * DataLoader details worth knowing: num_workers > 0 forks worker processes (the dataset and
#   collate_fn must be picklable: lambdas are not, functools.partial of a top-level function
#   is); pin_memory=True speeds host->GPU copies; set a torch.Generator (and worker_init_fn
#   seeding for numpy/random) for reproducible shuffling (pt15).
# * Pitfall: torch.tensor([]) is float32; an empty sequence would then be concatenated into an
#   int64 batch with a dtype error. Always pass dtype=torch.long for ids.
# * Related: pt07 (training loop), pt12 (ignore_index), ar02 (attention masks).
# <<< HIDE
