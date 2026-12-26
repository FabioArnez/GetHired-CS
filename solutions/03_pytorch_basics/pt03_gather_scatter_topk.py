"""pt03 · gather, scatter_add, masked_fill, topk  (medium · 20 min)

Skills: advanced indexing without loops: gather / scatter_add_ / index_add_ / topk / masked_fill
Similar: LLM sampling code, GNN message passing, per-token log-likelihoods
Why it matters: "pick the log-prob of each target token" (RLHF / DPO / perplexity code),
"top-k sampling" (every LLM decoder) and "average the features of each segment/node" (graph
nets, pooling objects in a world model) are one-liners if you know these primitives, and
painful Python loops if you do not. They also come up when interviewers ask you to vectorise.

Problem
-------
Implement, without Python loops over elements:

  * `target_log_probs(logits, targets) -> (B, T)`: logits (B, T, V) are unnormalised scores
    over a vocabulary of size V, targets (B, T) are int64 token ids. Return
    log softmax(logits[b, t])[targets[b, t]] for every (b, t). Must be numerically stable
    and differentiable w.r.t. logits.
  * `bincount(idx, n_bins) -> (n_bins,) int64`: idx is a 1-D int64 tensor with values in
    [0, n_bins); return how often each value occurs. Build it with `scatter_add_` (do not
    call torch.bincount, the tests compare against it).
  * `top_k_logits(logits, k) -> same shape as logits`: along the last dimension keep the
    k largest entries of each row and set every other entry to -inf (so that a following
    softmax gives them probability 0). If k >= the row length, return the logits unchanged.
    Do not modify the input. You may assume there are no ties at the k-th largest value.
  * `segment_mean(values, segment_ids, n_segments) -> (n_segments, D)`: values (N, D),
    segment_ids (N,) int64 in [0, n_segments). Row s of the output is the mean of the rows
    of `values` whose id is s, or zeros if segment s is empty. Keep the dtype of `values`.

Examples
--------
    logits = torch.tensor([[[0.0, 0.0, 0.0, 0.0]]]);  targets = torch.tensor([[2]])
    target_log_probs(logits, targets)                       -> [[-1.3863]]   (log 1/4)

    bincount(torch.tensor([0, 2, 2, 3]), n_bins=5)          -> [1, 0, 2, 1, 0]

    top_k_logits(torch.tensor([[1.0, 5.0, 3.0, 4.0]]), k=2) -> [[-inf, 5.0, -inf, 4.0]]

    values = torch.tensor([[1.0, 2.0], [3.0, 4.0], [10.0, 10.0]])
    segment_mean(values, torch.tensor([0, 0, 2]), n_segments=3)
                                                            -> [[2.0, 3.0], [0.0, 0.0], [10.0, 10.0]]

Aim for
-------
One or two tensor ops per function. For gather/scatter, say the index shape rule out loud:
the index tensor has the same number of dims as the source, and the output has the index's shape.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "target_log_probs: F.log_softmax(logits, dim=-1) first (stable), then pick one entry per row with "
    "gather. gather needs an index with the same number of dims: targets.unsqueeze(-1) is (B, T, 1).",
    "bincount: start from torch.zeros(n_bins, dtype=torch.long) and scatter_add_(0, idx, torch.ones_like(idx)): "
    "out[idx[i]] += 1 for every i, duplicates included.",
    "top_k_logits: logits.topk(k, dim=-1).values[..., -1:] is the k-th largest value of each row (kept as a "
    "column so it broadcasts). masked_fill(logits < kth, float('-inf')).",
    "segment_mean: sums = values.new_zeros(n_segments, D).index_add_(0, segment_ids, values); divide by the "
    "counts (your bincount), clamped to at least 1 so empty segments give 0 instead of nan.",
]
# <<< HIDE


def target_log_probs(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    logp = F.log_softmax(logits, dim=-1)  # (B, T, V), stable: never log(softmax)
    # gather along V: out[b, t, 0] = logp[b, t, targets[b, t]]
    return logp.gather(-1, targets.unsqueeze(-1)).squeeze(-1)  # (B, T)
    # <<< SOLUTION


def bincount(idx: torch.Tensor, n_bins: int) -> torch.Tensor:
    # >>> SOLUTION
    counts = torch.zeros(n_bins, dtype=torch.long, device=idx.device)
    # scatter_add_ accumulates duplicates; plain indexing counts[idx] += 1 would NOT
    return counts.scatter_add_(0, idx, torch.ones_like(idx, dtype=torch.long))
    # <<< SOLUTION


def top_k_logits(logits: torch.Tensor, k: int) -> torch.Tensor:
    # >>> SOLUTION
    if k >= logits.shape[-1]:
        return logits
    kth = logits.topk(k, dim=-1).values[..., -1:]  # (..., 1): smallest value that survives
    return logits.masked_fill(logits < kth, float("-inf"))  # out-of-place: input untouched
    # <<< SOLUTION


def segment_mean(values: torch.Tensor, segment_ids: torch.Tensor, n_segments: int) -> torch.Tensor:
    # >>> SOLUTION
    sums = values.new_zeros(n_segments, values.shape[1]).index_add_(0, segment_ids, values)
    counts = torch.zeros(n_segments, dtype=values.dtype, device=values.device)
    counts.index_add_(0, segment_ids, torch.ones_like(segment_ids, dtype=values.dtype))
    return sums / counts.clamp(min=1).unsqueeze(1)  # empty segment: 0 / 1 = 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * gather rule: out[i][j][k] = src[i][j][index[i][j][k]] for dim=2 (index replaces the
#   coordinate along `dim`, all other coordinates are shared). So index must have the same
#   ndim as src, and out.shape == index.shape. scatter/scatter_add_ are the transpose:
#   out[i][j][index[i][j][k]] (+)= src[i][j][k].
# * Why scatter_add_ and not `counts[idx] += 1`: advanced-index assignment with duplicate
#   indices is "last write wins", so [2, 2] increments bin 2 only once. index_put_(...,
#   accumulate=True), scatter_add_ and index_add_ all accumulate correctly.
# * target_log_probs is exactly -F.cross_entropy(logits.reshape(-1, V), targets.reshape(-1),
#   reduction="none").view(B, T). It is the building block of sequence log-likelihoods
#   (sum over t with a padding mask), perplexity, DPO/PPO ratios and "LLM-as-a-scorer"
#   uncertainty methods (length-normalised log-likelihood, token entropy).
# * top_k_logits with ties: the threshold rule keeps every entry equal to the k-th value, so it
#   may keep more than k. The alternative (scatter the topk values into a -inf tensor) keeps
#   exactly k and breaks ties arbitrarily. Both are used in practice; say which one you chose.
#   Top-p (nucleus) follow-up: sort descending, cumsum of softmax, mask where cumsum - p_i > p,
#   scatter the mask back to the original order.
# * segment_mean alternatives: torch.scatter_reduce(..., reduce="mean", include_self=False)
#   (needs the index expanded to (N, D)), or a one-hot matrix M (n_segments, N) and M @ values
#   (O(N * n_segments) memory: fine for small n_segments, wasteful for graphs).
# * Complexity: all four are O(numel) (top-k is O(V log k) per row). index_add_/scatter_add_
#   with float values are non-deterministic on GPU (atomic adds in varying order).
# * Related: pt02 (reshape), pt12 (cross-entropy from scratch), 02_numpy (the NumPy equivalents).
# <<< HIDE
