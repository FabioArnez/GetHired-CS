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


def target_log_probs(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def bincount(idx: torch.Tensor, n_bins: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def top_k_logits(logits: torch.Tensor, k: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def segment_mean(values: torch.Tensor, segment_ids: torch.Tensor, n_segments: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
