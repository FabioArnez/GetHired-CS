"""ds02 · Collectives 101: all_reduce, all_gather, broadcast  (medium · 25 min)

Skills: torch.distributed primitives, what each rank holds          Similar: scale interviews
Why it matters: every "how would you scale this to 64 GPUs?" answer is built from three
collectives. You should be able to say which one a technique needs and what it costs.
These functions run on 2 CPU processes (gloo backend) in the tests, exactly as on GPUs.

Problem
-------
Each function is called on every rank of an initialised process group, with that rank's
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


def global_mean(x_local: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def global_mean_uneven(x_local: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def gather_rows(x_local: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def broadcast_from_zero(t: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
