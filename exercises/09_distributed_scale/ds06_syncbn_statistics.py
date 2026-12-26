"""ds06 · SyncBatchNorm Statistics  (medium · 30 min)

Skills: sufficient statistics, uneven shards, numerically safe variance, running stats     Similar: nn.SyncBatchNorm
Why it matters: with 2-8 images per GPU (detection, video, high-resolution world models), per-GPU BatchNorm
statistics are noise and training degrades; SyncBatchNorm computes them over the global batch. It is the
simplest "reduce sufficient statistics, not results" problem, and the variance formula hides a numerical trap.

Problem
-------
Each function is called on every rank with x_local of shape (n_r, C, *spatial): n_r samples (it may differ
between ranks, and may be 1), C channels, any number of spatial dims (none for (n_r, C)). Statistics are per
channel, over the samples AND spatial positions of ALL ranks. Inputs do not require grad (forward only).

1. `global_moments(x_local) -> (mean (C,), var (C,), count)`: the global per-channel mean, the BIASED
   variance (divide by count) and count = total number of values per channel (int), identical on every
   rank. All-reduce ONE packed tensor of (sum, sum of squares, count). Accumulate in float64 and return the
   moments in x_local's dtype: E[x^2] - E[x]^2 cancels catastrophically in float32 when |mean| >> std
   (the tests include such a batch).
2. `sync_batch_norm(x_local, weight, bias, running_mean=None, running_var=None, momentum=0.1, eps=1e-5)`:
   training-mode BatchNorm of the local batch with the global statistics:
       y = (x_local - mean) / sqrt(var + eps) * weight + bias      (weight, bias: (C,), broadcast over dim 1)
   If running_mean / running_var are given, update them in place like nn.BatchNorm:
       running_mean = (1 - momentum) * running_mean + momentum * mean
       running_var  = (1 - momentum) * running_var  + momentum * var * count / (count - 1)   (unbiased)
   Return y (same shape as x_local). Do not modify x_local.

Examples
--------
    3 ranks with 1, 2 and 5 rows of shape (n_r, 4): every rank's output equals the matching rows of
    nn.BatchNorm1d(4) applied to the 8 concatenated rows, and the running stats match its buffers.
    The rank with a single row would output `bias` everywhere with local statistics (x - mean = 0).

Aim for
-------
One all_reduce per call. Reshape the (C,) statistics to (1, C, 1, ..., 1) to broadcast.
"""

from __future__ import annotations

import torch
import torch.distributed as dist


def global_moments(x_local: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, int]:
    # TODO: your code here
    raise NotImplementedError


def sync_batch_norm(
    x_local: torch.Tensor,
    weight: torch.Tensor,
    bias: torch.Tensor,
    running_mean: torch.Tensor | None = None,
    running_var: torch.Tensor | None = None,
    momentum: float = 0.1,
    eps: float = 1e-5,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
