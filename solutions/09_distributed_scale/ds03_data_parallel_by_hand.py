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

# >>> HIDE
HINTS = [
    "dist.broadcast(t, src=0) overwrites t in place on every rank; do it under torch.no_grad() for "
    "each tensor in model.parameters() and model.buffers().",
    "Averaging = dist.all_reduce(g, op=dist.ReduceOp.SUM) then divide by dist.get_world_size().",
    "Bucket it: flat = torch.cat([g.reshape(-1) for g in grads]); all-reduce flat once; then copy the "
    "slices back with g.copy_(flat[i:i + g.numel()].view_as(g)).",
    "For the returned loss, all-reduce a detached copy of the local loss and divide by the world size.",
]
# <<< HIDE


def broadcast_parameters(model: nn.Module) -> None:
    # >>> SOLUTION
    with torch.no_grad():
        for t in [*model.parameters(), *model.buffers()]:
            dist.broadcast(t, src=0)  # in place: every rank now holds rank 0's values
    # <<< SOLUTION


def allreduce_gradients(model: nn.Module) -> None:
    # >>> SOLUTION
    grads = [p.grad for p in model.parameters() if p.grad is not None]
    if not grads:
        return
    # One bucket: a single large collective is far cheaper than many small ones (latency per call).
    flat = torch.cat([g.reshape(-1) for g in grads])
    dist.all_reduce(flat, op=dist.ReduceOp.SUM)
    flat /= dist.get_world_size()  # average, so the step equals the full-batch step
    offset = 0
    for g in grads:
        n = g.numel()
        g.copy_(flat[offset : offset + n].view_as(g))
        offset += n
    # <<< SOLUTION


def data_parallel_step(
    model: nn.Module, optimizer: torch.optim.Optimizer, x_local: torch.Tensor, y_local: torch.Tensor
) -> float:
    # >>> SOLUTION
    optimizer.zero_grad(set_to_none=True)
    loss = F.mse_loss(model(x_local), y_local)
    loss.backward()
    allreduce_gradients(model)  # real DDP launches this per bucket DURING backward
    optimizer.step()
    logged = loss.detach().clone()
    dist.all_reduce(logged, op=dist.ReduceOp.SUM)  # log the global loss, not rank 0's shard
    return (logged / dist.get_world_size()).item()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why average: each rank's loss is a mean over its B rows, so (1/W) sum_r grad L_r is the gradient
#   of the mean over all W*B rows. Summing multiplies the gradient by W: with SGD that silently
#   multiplies the learning rate by W (the test's "sum" run diverges from the reference). With Adam
#   the bug nearly hides (Adam is scale-invariant up to eps), but it still changes gradient
#   clipping (the norm is W times larger) and the balance with coupled L2 weight decay.
# * Equal shard sizes matter: with uneven B_r, the mean of local means is not the global mean.
#   DistributedSampler pads (repeats samples) or drops the tail to keep shards equal; for exact
#   evaluation, all-reduce (sum of losses, count) instead of averaging means (ds02).
# * What real DDP adds: (1) gradients are grouped into ~25 MB buckets in reverse order of use; an
#   autograd hook fires the bucket's all-reduce as soon as its last gradient is ready, overlapping
#   communication with the rest of backward; (2) parameters and buffers are broadcast from rank 0
#   at construction, and buffers again before every forward (broadcast_buffers=True: rank 0's
#   BatchNorm running stats win); (3) find_unused_parameters=True is needed if some parameters get
#   no gradient in a step, otherwise the reducer waits forever for their bucket.
# * Gradient accumulation: over k micro-batches, wrap the first k-1 backward passes in
#   `with model.no_sync():` so gradients accumulate locally and only the last one all-reduces.
#   Divide each micro-batch loss by k. Global batch = micro_batch * k * W.
# * 1 -> 64 GPUs at fixed per-GPU batch multiplies the global batch by 64: retune the learning rate
#   (linear scaling rule for SGD, roughly sqrt for Adam, plus warmup), or keep the global batch
#   fixed and shrink the per-GPU batch (watch BatchNorm, ds06).
# * Replicas stay identical because they start identical (broadcast) and apply identical updates
#   (same averaged gradients, deterministic optimizer). Anything rank-dependent in the update
#   (different random projections, a per-rank EMA, a local gradient clip norm) breaks this.
#   Clip AFTER the all-reduce, using the global norm.
# * Cost: ring all-reduce sends and receives ~2 (W-1)/W times the gradient size per rank per step,
#   independent of W: a 7B model in bf16 moves ~28 GB per rank per step.
# * Follow-ups: ZeRO-1/2 (reduce-scatter gradients, each rank updates its shard of the optimizer
#   state, all-gather the parameters) cost the same bandwidth as DDP; FSDP (ZeRO-3) ~1.5x.
#   Related: ds02 collectives, ds04 gradients through gathers, ds06 SyncBatchNorm.
# <<< HIDE
