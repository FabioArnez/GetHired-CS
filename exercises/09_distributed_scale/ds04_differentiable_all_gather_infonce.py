"""ds04 · Differentiable all_gather and Distributed InfoNCE  (hard · 40 min)

Skills: autograd.Function around a collective, global negatives, loss scaling under DDP   Similar: CLIP, SimCLR
Why it matters: contrastive and JEPA-style objectives improve with more negatives, so multi-GPU code
gathers embeddings from every rank. The classic bug is a gather that silently cuts the gradient: the
loss value is identical, training runs, but it optimizes a different objective. Expect "where does the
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
     * L2-normalize q_local and k_local along D;
     * Q = gather(q), K = gather(k): (W*B, D). Call the `gather` argument (the tests swap in broken gathers);
     * logits_qk = q @ K.T / temperature and logits_kq = k @ Q.T / temperature, both (B, W*B);
     * the positive of local row i is global column rank*B + i;
     * return (CE(logits_qk) + CE(logits_kq)) / 2, each cross-entropy averaged over the B local rows.

Loss-scaling convention (the one DDP needs)
-------------------------------------------
Rank r backpropagates its own L_r. With the backward above, rank r receives d(sum_k L_k)/d x_r, which is
W * dL_global/d x_r, where L_global = (1/W) sum_k L_k is exactly the single-process loss on the whole
concatenated batch. DDP then averages parameter gradients over ranks (divides by W), so the optimizer sees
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


class AllGatherWithGrad(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x_local: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_out: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


def all_gather_with_grad(x_local: torch.Tensor) -> torch.Tensor:
    """(B, D) on every rank -> (W*B, D), differentiable w.r.t. every rank's x_local."""
    return AllGatherWithGrad.apply(x_local)


def distributed_info_nce(
    q_local: torch.Tensor,
    k_local: torch.Tensor,
    temperature: float = 0.1,
    gather: Callable[[torch.Tensor], torch.Tensor] = all_gather_with_grad,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
