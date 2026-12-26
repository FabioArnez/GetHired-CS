"""ds04 · Differentiable all_gather and Distributed InfoNCE  (hard · 40 min)

Skills: autograd.Function around a collective, global negatives, loss scaling under DDP   Similar: CLIP, SimCLR
Why it matters: contrastive and JEPA-style objectives improve with more negatives, so multi-GPU code
gathers embeddings from every rank. The classic bug is a gather that silently cuts the gradient: the
loss value is identical, training runs, but it optimises a different objective. Expect "where does the
gradient of the negatives go?" and "why is the loss scale right?".

Problem
-------
World size W; every rank holds B rows; rank r's rows are rows r*B .. (r+1)*B - 1 of the global batch.

1. `AllGatherWithGrad`, a torch.autograd.Function (`all_gather_with_grad(x)` calls it, given):
     forward(ctx, x_local (B, D)) -> (W*B, D): all ranks' x_local concatenated in rank order.
     backward(ctx, grad_out (W*B, D)) -> (B, D): slice r of the output was used by EVERY rank's loss, so
       d(sum_k L_k)/d x_r = sum over ranks k of slice r of rank k's grad_out. Sum grad_out across ranks
       and return this rank's slice.
   Plain dist.all_gather is not recorded by autograd: the gathered tensor is a constant.
2. `distributed_info_nce(q_local, k_local, temperature=0.1, gather=all_gather_with_grad) -> scalar`
   Symmetric InfoNCE with negatives from all ranks (CLIP-style); row i of q_local is the positive of row i
   of k_local.
     * L2-normalise q_local and k_local along D;
     * Q = gather(q), K = gather(k): (W*B, D). Call the `gather` argument (the tests swap in broken gathers);
     * logits_qk = q @ K.T / temperature and logits_kq = k @ Q.T / temperature, both (B, W*B);
     * the positive of local row i is global column rank*B + i;
     * return (CE(logits_qk) + CE(logits_kq)) / 2, each cross-entropy averaged over the B local rows.

Loss-scaling convention (the one DDP needs)
-------------------------------------------
Rank r backpropagates its own L_r. With the backward above, rank r receives d(sum_k L_k)/d x_r, which is
W * dL_global/d x_r, where L_global = (1/W) sum_k L_k is exactly the single-process loss on the whole
concatenated batch. DDP then averages parameter gradients over ranks (divides by W), so the optimiser sees
dL_global/d theta: the same step as single-process training on the global batch. This is also the
convention of torch.distributed.nn.functional.all_gather.

Shapes
------
    q_local, k_local (B, D) -> Q, K (W*B, D) -> logits (B, W*B) -> labels (B,) = rank*B + arange(B)

Aim for
-------
No Python loops over ranks or rows in the loss. Say which slice of the gradient each rank keeps and why
the forward value alone cannot reveal a broken gather.
"""

from __future__ import annotations

from collections.abc import Callable

import torch
import torch.distributed as dist
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "forward: parts = [torch.empty_like(x) for _ in range(W)]; dist.all_gather(parts, x.contiguous()); "
    "return torch.cat(parts). Save the rank and B on ctx for the backward.",
    "backward: every rank's loss used every slice, so the total gradient for slice r is the SUM of all "
    "ranks' grad_out[slice r]: all-reduce (SUM) a copy of grad_out, then return rows rank*B:(rank+1)*B.",
    "The loss: labels = torch.arange(B) + dist.get_rank() * B; F.cross_entropy(q @ K.T / temperature, "
    "labels) and the same with the roles of q and k swapped.",
    "Normalise BEFORE gathering (F.normalize(x, dim=-1)): cheaper, and the gradient then flows through "
    "the normalisation on the rank that owns the row.",
]
# <<< HIDE


class AllGatherWithGrad(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x_local: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        world = dist.get_world_size()
        x_local = x_local.contiguous()
        parts = [torch.empty_like(x_local) for _ in range(world)]
        dist.all_gather(parts, x_local)
        ctx.rank, ctx.batch = dist.get_rank(), x_local.shape[0]
        return torch.cat(parts, dim=0)
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad_out: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        grad = grad_out.contiguous().clone()  # never all-reduce autograd's buffer in place
        dist.all_reduce(grad, op=dist.ReduceOp.SUM)  # sum_k dL_k / d(gathered)
        start = ctx.rank * ctx.batch
        return grad[start : start + ctx.batch]  # keep the slice this rank owns
        # <<< SOLUTION


def all_gather_with_grad(x_local: torch.Tensor) -> torch.Tensor:
    """(B, D) on every rank -> (W*B, D), differentiable w.r.t. every rank's x_local."""
    return AllGatherWithGrad.apply(x_local)


def distributed_info_nce(
    q_local: torch.Tensor,
    k_local: torch.Tensor,
    temperature: float = 0.1,
    gather: Callable[[torch.Tensor], torch.Tensor] = all_gather_with_grad,
) -> torch.Tensor:
    # >>> SOLUTION
    B = q_local.shape[0]
    q = F.normalize(q_local, dim=-1)
    k = F.normalize(k_local, dim=-1)
    Q, K = gather(q), gather(k)  # (W*B, D): negatives from every rank
    labels = torch.arange(B, device=q.device) + dist.get_rank() * B  # positives sit at the global row index
    loss_qk = F.cross_entropy(q @ K.T / temperature, labels)  # local queries vs all keys
    loss_kq = F.cross_entropy(k @ Q.T / temperature, labels)  # local keys vs all queries
    return 0.5 * (loss_qk + loss_kq)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * What a non-differentiable gather loses: with Q = dist.all_gather(...) the other ranks' rows are
#   constants, so rank r's rows never receive the gradient of being a NEGATIVE in the other ranks'
#   losses (the "push away" term). The common half-fix, gathered[rank] = x_local (SimCLR/MoCo code),
#   restores the local path but still drops the cross-rank terms. The forward value is identical in
#   all three cases, so the loss curve at step 0 cannot tell you; a gradient check against a
#   single-process run on the global batch can (that is the test).
# * Why SUM in the backward: L_total = sum_k L_k and x_r enters every L_k through the gather.
#   Averaging instead (all-reduce then / W) gives dL_global/dx_r; after DDP's own / W the gradient
#   is W times too small, i.e. the contrastive term's weight silently shrinks with the GPU count.
#   Some codebases instead multiply the loss by W; pick one convention and write it down.
# * Communication: this backward all-reduces the full (W*B, D) gradient and keeps 1/W of it. On
#   NCCL, a reduce_scatter does the same with half the traffic; torch.distributed.nn.functional
#   .all_gather does that on NCCL and emulates it with all_to_all on other backends. On torch >= 2.x
#   that helper warns it is deprecated in favour of the functional collectives, which is why writing
#   the Function yourself (10 lines) is worth knowing.
# * Every rank must call backward through the gather (a collective in backward): a rank that skips
#   the loss, e.g. because of a NaN guard, deadlocks the others.
# * Cost: logits are (B, W*B) per rank, i.e. O(W * B^2 * D) FLOPs and the softmax sees W*B - 1
#   negatives. Large-batch CLIP training (32k global batch) uses the same "local rows vs global
#   columns" split, so no rank materialises the full (W*B x W*B) logit matrix.
# * Temperature: a learnable log-temperature (CLIP) must be identical on all ranks; DDP keeps it so
#   because it is a parameter whose gradient is averaged like any other.
# * Follow-ups: MoCo's queue instead of large batches; SigLIP's sigmoid loss (no global softmax, so
#   ranks can exchange key chunks in a ring); JEPA/VICReg/SIGReg losses need global STATISTICS, not
#   global negatives (ds05). Related: ds02 (plain all_gather), ds03 (DDP averaging).
# <<< HIDE
