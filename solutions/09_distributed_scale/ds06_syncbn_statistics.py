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

# >>> HIDE
HINTS = [
    "Reduce over every dim except 1: dims = [0, *range(2, x.dim())]. Values per channel on this rank: "
    "x.numel() // x.shape[1].",
    "packed = torch.cat([x.sum(dims), (x * x).sum(dims), torch.tensor([n])]) in float64; one "
    "dist.all_reduce(packed) (SUM); then split it into (C,), (C,), (1,).",
    "mean = s / n; var = ss / n - mean**2 (clamp at 0); cast both back to x.dtype.",
    "Broadcast with .view(1, -1, *[1] * (x.dim() - 2)). Unbiased running variance uses the GLOBAL count: "
    "var * n / (n - 1).",
]
# <<< HIDE


def global_moments(x_local: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, int]:
    # >>> SOLUTION
    C = x_local.shape[1]
    dims = [0, *range(2, x_local.dim())]  # every dim except the channel dim
    x64 = x_local.double()  # float64 sums: E[x^2] - E[x]^2 is safe unless |mean| / std > ~1e7
    n_local = x_local.numel() // C
    packed = torch.cat([x64.sum(dims), (x64 * x64).sum(dims), torch.tensor([float(n_local)], dtype=torch.float64)])
    dist.all_reduce(packed, op=dist.ReduceOp.SUM)  # sufficient statistics: exact under any split
    s, ss, n = packed[:C], packed[C : 2 * C], packed[-1]
    mean = s / n
    var = (ss / n - mean * mean).clamp_min(0.0)  # biased (population) variance
    return mean.to(x_local.dtype), var.to(x_local.dtype), int(n.item())
    # <<< SOLUTION


def sync_batch_norm(
    x_local: torch.Tensor,
    weight: torch.Tensor,
    bias: torch.Tensor,
    running_mean: torch.Tensor | None = None,
    running_var: torch.Tensor | None = None,
    momentum: float = 0.1,
    eps: float = 1e-5,
) -> torch.Tensor:
    # >>> SOLUTION
    mean, var, count = global_moments(x_local)
    shape = (1, -1, *[1] * (x_local.dim() - 2))  # (C,) -> (1, C, 1, ..., 1)
    x_hat = (x_local - mean.view(shape)) / torch.sqrt(var.view(shape) + eps)
    y = x_hat * weight.view(shape) + bias.view(shape)
    if running_mean is not None and running_var is not None:
        with torch.no_grad():
            unbiased = var * count / max(count - 1, 1)  # nn.BatchNorm tracks the UNBIASED variance
            running_mean.mul_(1 - momentum).add_(momentum * mean)
            running_var.mul_(1 - momentum).add_(momentum * unbiased)
    return y
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why sums and not per-rank (mean, var): the mean of per-rank means is wrong for uneven n_r, and
#   the mean of per-rank variances misses the between-rank spread of the means (law of total
#   variance: Var = E[Var_r] + Var[E_r]). Sums, sums of squares and counts add up exactly.
# * The numerical trap: var = E[x^2] - E[x]^2 subtracts two numbers of size mean^2. In float32
#   (~7 digits), with mean 1e3 and std 1 the two terms are ~1e6 and their difference ~1 is lost to
#   rounding (error ~0.1 or worse, even negative variances). Remedies: accumulate in float64 (here),
#   subtract a shift first (any rough estimate of the mean, e.g. the running mean), or combine
#   per-rank (count, mean, M2) with Chan et al.'s parallel formula:
#       n = n_a + n_b;  delta = mean_b - mean_a;  mean = mean_a + delta * n_b / n
#       M2 = M2_a + M2_b + delta^2 * n_a * n_b / n;  var = M2 / n
#   Welford's algorithm is the streaming (one sample at a time) special case. PyTorch's SyncBatchNorm
#   all-gathers each rank's (mean, invstd, count) and combines them this way
#   (torch.batch_norm_gather_stats_with_counts), which also handles ranks with count 0.
# * Backward: y depends on every rank's inputs through mean and var, so the backward needs two more
#   all-reduced quantities per channel, sum(dy) and sum(dy * x_hat). torch's SyncBatchNorm does this
#   explicitly; with an autograd-aware all-reduce (ds04, ds05) of the packed sums you get it for free.
#   A plain dist.all_reduce gives the right forward and a silently wrong backward.
# * When it matters: with 2 images per GPU the statistics come from 2 samples whose pixels are
#   strongly correlated, so they jump from step to step (effectively a tiny sample), the
#   normalization injects noise, and the train/eval gap (batch vs running stats) grows. With 64
#   GPUs x 2 images, SyncBN estimates from 128 samples. Alternatives: GroupNorm / LayerNorm (no
#   batch dependence, the default in transformers and diffusion models), frozen BN for detectors.
# * DDP interplay: DDP with broadcast_buffers=True overwrites every rank's running stats with rank
#   0's before each forward; with SyncBN the running stats are identical anyway. Convert with
#   nn.SyncBatchNorm.convert_sync_batchnorm(model) before wrapping in DDP.
# * Cost: one all-reduce of 2C + 1 numbers per BN layer per forward (and 2C in backward): latency-
#   bound, not bandwidth-bound, so it serializes dozens of tiny collectives into the step.
# * Follow-ups: "BN in SSL" (SimCLR needed global BN to stop the model cheating via batch
#   statistics; MoCo shuffles BN across GPUs for the same reason). Related: ds02 uneven means,
#   ds05 SIGReg (same pattern with characteristic-function means).
# <<< HIDE
