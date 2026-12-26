"""ds03 · Data Parallelism by Hand  (medium · 30 min)

Skills: gradient all-reduce, world-size scaling, replica consistency         Similar: torch DDP internals
Why it matters: DDP is "one all-reduce of the gradients per step". Writing it yourself is the fastest way to
explain and debug it: why replicas stay identical, why gradients are averaged and not summed, what changes
when you go from 1 to 64 GPUs, and why the loss printed by rank 0 is not the training loss.

Problem
-------
Each function is called on every rank of an initialized process group (torch.distributed as `dist`). Every
rank builds the same architecture and holds its own shard of the batch.

1. `broadcast_parameters(model)`: overwrite every parameter AND buffer of `model`, in place, with rank 0's
   values (DDP does this when it wraps a model, so that all replicas start identical).
2. `allreduce_gradients(model)`: replace every parameter's `.grad` by its average over ranks, in place.
   Skip parameters whose `.grad` is None (frozen or unused; the same parameters on every rank here).
3. `data_parallel_step(model, optimizer, x_local, y_local) -> float`: one training step on the local shard:
   zero the gradients, loss = F.mse_loss(model(x_local), y_local) (a mean over the local rows), backward,
   average the gradients across ranks, optimizer.step(). Return the GLOBAL mean loss as a Python float:
   the average of the ranks' local losses, identical on every rank.

Every rank holds the same number of rows, so the mean of the local mean losses is the full-batch mean
loss, and the average of the local gradients is the full-batch gradient. After every step, each replica
must equal the model that a single process gets by taking the same step on the concatenated batch.

Examples
--------
    2 ranks, x = cat([x_0, x_1]) with 4 rows each, SGD(lr=0.1, momentum=0.9), 3 steps:
    rank 0 and rank 1 end with identical parameters == single-process training on x (8 rows).
    Summing instead of averaging == single-process training with lr * world_size: different weights.

Aim for
-------
One collective for all gradients (flatten them into a single buffer, like a DDP bucket), not one
per parameter. Know what to say about overlap with backward, no_sync and the learning rate.
"""

from __future__ import annotations

import torch
import torch.distributed as dist
import torch.nn as nn
import torch.nn.functional as F


def broadcast_parameters(model: nn.Module) -> None:
    # TODO: your code here
    raise NotImplementedError


def allreduce_gradients(model: nn.Module) -> None:
    # TODO: your code here
    raise NotImplementedError


def data_parallel_step(
    model: nn.Module, optimizer: torch.optim.Optimizer, x_local: torch.Tensor, y_local: torch.Tensor
) -> float:
    # TODO: your code here
    raise NotImplementedError
