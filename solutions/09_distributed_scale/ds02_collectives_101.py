"""ds02 · Collectives 101: all_reduce, all_gather, broadcast  (medium · 25 min)

Skills: torch.distributed primitives, what each rank holds          Similar: scale interviews
Why it matters: every "how would you scale this to 64 GPUs?" answer is built from three
collectives. You should be able to say which one a technique needs and what it costs.
These functions run on 2 CPU processes (gloo backend) in the tests, exactly as on GPUs.

Problem
-------
Each function is called on every rank of an initialized process group, with that rank's
local data. Use torch.distributed (imported as `dist`); `dist.get_rank()` and
`dist.get_world_size()` tell you where you are.

1. `global_mean(x_local)`: x_local is (n_local, D), the same n_local on every rank.
   Return the (D,) mean over ALL rows of all ranks, identical on every rank.
2. `global_mean_uneven(x_local)`: like 1, but n_local differs across ranks. Still return
   the exact mean over all rows (not the mean of per-rank means).
3. `gather_rows(x_local)`: return the (world_size * n_local, D) concatenation of every
   rank's x_local, in rank order, on every rank.
4. `broadcast_from_zero(t)`: return rank 0's version of t on every rank (e.g. to share a
   random seed or initial weights).

Aim for
-------
Do not mutate the caller's tensor in place (clone before an in-place collective).
Know the cost: all_reduce moves ~2x the tensor size per rank (ring), all_gather ~1x the output.
"""

from __future__ import annotations

import torch
import torch.distributed as dist

# >>> HIDE
HINTS = [
    "dist.all_reduce(t, op=dist.ReduceOp.SUM) sums t across ranks IN PLACE — clone first.",
    "For the uneven mean, all-reduce the sum of rows AND the row count, then divide.",
    "dist.all_gather(list_of_empty_tensors, x_local) fills the list in rank order; torch.cat it.",
    "dist.broadcast(t, src=0) overwrites t on every rank with rank 0's values (clone first).",
]
# <<< HIDE


def global_mean(x_local: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    mean = x_local.mean(dim=0).clone()
    dist.all_reduce(mean, op=dist.ReduceOp.SUM)
    return mean / dist.get_world_size()  # valid because every rank has the same n_local
    # <<< SOLUTION


def global_mean_uneven(x_local: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    total = x_local.sum(dim=0)
    count = torch.tensor([float(x_local.shape[0])], dtype=total.dtype)
    packed = torch.cat([total, count])  # one collective instead of two
    dist.all_reduce(packed, op=dist.ReduceOp.SUM)
    return packed[:-1] / packed[-1]
    # <<< SOLUTION


def gather_rows(x_local: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    parts = [torch.empty_like(x_local) for _ in range(dist.get_world_size())]
    dist.all_gather(parts, x_local.contiguous())
    return torch.cat(parts, dim=0)
    # <<< SOLUTION


def broadcast_from_zero(t: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    out = t.clone()
    dist.broadcast(out, src=0)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Mean of per-rank means is only the global mean when every rank has the same count.
#   The same trap appears in SyncBatchNorm (ds06) and in DDP-correct SIGReg (ds05): reduce
#   sufficient statistics (sums, counts, sums of squares, characteristic-function means),
#   never nonlinear functions of them.
# * dist.all_gather does NOT carry gradients back to other ranks; for contrastive losses
#   with gathered negatives you need torch.distributed.nn.functional.all_gather (ds04).
# * DDP itself = one all_reduce (averaging) of gradients per bucket, overlapped with backward.
# <<< HIDE
