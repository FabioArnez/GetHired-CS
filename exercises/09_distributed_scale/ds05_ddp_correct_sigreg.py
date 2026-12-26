"""ds05 · DDP-Correct SIGReg  (hard · 40 min)

Skills: sufficient statistics across ranks, differentiable all_reduce, shared randomness     Similar: wm03, LeJEPA
Why it matters: SIGReg (LeJEPA, LeWorldModel) compares the empirical characteristic function of projected
embeddings with the Gaussian one. It is a BATCH statistic, so under DDP each GPU sees only B/W samples and
the naive port silently changes the regulariser: wrong batch size N, statistics averaged after a nonlinearity,
different random projections per GPU, a gradient scale that shrinks with the GPU count. "Make your SIGReg
correct on 64 GPUs" is a natural follow-up to implementing it.

Problem
-------
The given `sigreg(proj, A)` is the single-process statistic (LeWorldModel conventions):
    proj (T, B, D); A (D, M) with unit-norm columns; t = linspace(0, 3, 17);
    w = trapezoid weights 2*dt (dt at both endpoints) times phi(t) = exp(-t^2 / 2);
    x_t = (proj @ A)[..., None] * t                                   (T, B, M, K)
    err = (mean_B cos(x_t) - phi)^2 + (mean_B sin(x_t))^2              (T, M, K)
    statistic = mean over T and M of (err @ w) * N,  N = batch size.

Write, for rank r of W ranks holding proj_local (T, B_r, D) (B_r may differ between ranks):

1. `sigreg_projections(dim, num_proj, step) -> A (dim, num_proj)`: identical on every rank. Sample
   torch.randn(dim, num_proj, generator=g) with g = torch.Generator().manual_seed(step), then divide each
   column by its L2 norm. Do NOT touch the global RNG (it drives dropout and augmentation, and is seeded
   differently on each rank).
2. `AllReduceSum`, a torch.autograd.Function (`all_reduce_sum(x)` calls it, given): forward returns the sum
   of x over ranks (without modifying x); backward returns the sum over ranks of the incoming gradient
   (the gradient of sum_k L_k: every rank's loss used the reduced value).
3. `sigreg_ddp(proj_local, A) -> scalar`: the statistic of the GLOBAL batch, identical on every rank.
   The empirical characteristic function is a sample MEAN, so reduce its sums exactly: all-reduce
   (differentiably) sum_B cos(x_t) and sum_B sin(x_t), and the sample count, then finish the formula with
   N = sum_r B_r. Never average per-rank statistics (err is nonlinear in the means).

Gradient convention (as in ds04): every rank computes the same statistic S and backpropagates it; rank r
must receive d(sum_k S)/d proj_r = W * dS/d proj_r. DDP's averaging over ranks then yields exactly dS/d theta,
so the SIGReg weight lambda means the same on 1 GPU and on 64.

Shapes
------
    proj_local (T, B_r, D) @ A (D, M) -> (T, B_r, M) -> x_t (T, B_r, M, K)
    sums over B_r -> (2, T, M, K) -> all-reduced: only 2*T*M*K floats travel, independent of the batch.

Aim for
-------
One differentiable all-reduce for the cos and sin sums together. Say why A must be shared, why N must be
the global batch, and what the communication costs.
"""

from __future__ import annotations

import torch
import torch.distributed as dist

KNOTS = 17
T_MAX = 3.0


def sigreg_knots() -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """t (K,), phi(t) (K,), quadrature weights w (K,) including phi."""
    t = torch.linspace(0, T_MAX, KNOTS)
    dt = T_MAX / (KNOTS - 1)
    trap = torch.full((KNOTS,), 2 * dt)  # 2 * dt: the integrand is even, integrate [0, 3] and double
    trap[[0, -1]] = dt
    phi = torch.exp(-t.square() / 2)
    return t, phi, trap * phi


def sigreg(proj: torch.Tensor, A: torch.Tensor) -> torch.Tensor:
    """Single-process SIGReg. proj (T, B, D), A (D, M) -> scalar."""
    t, phi, w = sigreg_knots()
    x_t = (proj @ A).unsqueeze(-1) * t  # (T, B, M, K)
    err = (x_t.cos().mean(-3) - phi).square() + x_t.sin().mean(-3).square()  # (T, M, K)
    statistic = (err @ w) * proj.size(-2)  # (T, M), times N = batch size
    return statistic.mean()


def sigreg_projections(dim: int, num_proj: int, step: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


class AllReduceSum(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_out: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


def all_reduce_sum(x: torch.Tensor) -> torch.Tensor:
    """Sum of x over ranks, differentiable (gradient of the sum of all ranks' losses)."""
    return AllReduceSum.apply(x)


def sigreg_ddp(proj_local: torch.Tensor, A: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
