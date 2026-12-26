"""ds05 · DDP-Correct SIGReg  (hard · 40 min)

Skills: sufficient statistics across ranks, differentiable all_reduce, shared randomness     Similar: wm03, LeJEPA
Why it matters: SIGReg (LeJEPA, LeWorldModel) compares the empirical characteristic function of projected
embeddings with the Gaussian one. It is a BATCH statistic, so under DDP each GPU sees only B/W samples and
the naive port silently changes the regularizer: wrong batch size N, statistics averaged after a nonlinearity,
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

# >>> HIDE
HINTS = [
    "Projections: g = torch.Generator().manual_seed(step); A = torch.randn(dim, num_proj, generator=g); "
    "A / A.norm(dim=0, keepdim=True). A private generator leaves the global RNG alone.",
    "AllReduceSum: forward clones x and dist.all_reduce(..., SUM)s the clone; backward does the same to "
    "grad_out. The backward of 'sum over ranks' is 'sum over ranks' because every rank's loss used the sum.",
    "sigreg_ddp: x_t exactly as in sigreg; sums = torch.stack([x_t.cos().sum(-3), x_t.sin().sum(-3)]); "
    "sums = all_reduce_sum(sums). The count needs no gradient: a plain dist.all_reduce on a tensor.",
    "Then cos_mean, sin_mean = sums / N; err = (cos_mean - phi)^2 + sin_mean^2; return ((err @ w) * N).mean().",
]
# <<< HIDE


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
    # >>> SOLUTION
    g = torch.Generator().manual_seed(step)  # same seed on every rank -> same A, global RNG untouched
    A = torch.randn(dim, num_proj, generator=g)
    return A / A.norm(dim=0, keepdim=True)
    # <<< SOLUTION


class AllReduceSum(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        out = x.clone(memory_format=torch.contiguous_format)
        dist.all_reduce(out, op=dist.ReduceOp.SUM)
        return out
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad_out: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        grad = grad_out.clone(memory_format=torch.contiguous_format)
        dist.all_reduce(grad, op=dist.ReduceOp.SUM)  # d(sum_k L_k)/dx_r = sum_k dL_k/d(sum)
        return grad
        # <<< SOLUTION


def all_reduce_sum(x: torch.Tensor) -> torch.Tensor:
    """Sum of x over ranks, differentiable (gradient of the sum of all ranks' losses)."""
    return AllReduceSum.apply(x)


def sigreg_ddp(proj_local: torch.Tensor, A: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    t, phi, w = sigreg_knots()
    x_t = (proj_local @ A).unsqueeze(-1) * t  # (T, B_r, M, K)
    # Sufficient statistics of the empirical characteristic function: sums over the local batch.
    sums = torch.stack([x_t.cos().sum(-3), x_t.sin().sum(-3)])  # (2, T, M, K)
    sums = all_reduce_sum(sums)  # one differentiable collective
    count = torch.tensor([float(proj_local.size(-2))])
    dist.all_reduce(count, op=dist.ReduceOp.SUM)  # no gradient needed for the count
    n_global = count.item()
    cos_mean, sin_mean = sums / n_global
    err = (cos_mean - phi).square() + sin_mean.square()  # (T, M, K)
    statistic = (err @ w) * n_global  # N = GLOBAL batch size
    return statistic.mean()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The three classic mistakes, each caught by the tests:
#   (1) averaging per-rank statistics: err is quadratic in the ECF means, so mean_r S_r != S.
#       Write err ~ delta^2 + noise/B, with delta the population deviation from the Gaussian ECF.
#       Then S = N * err ~ N delta^2 + O(1), but mean_r S_r ~ (N / W) delta^2 + O(1): the part
#       that measures non-Gaussianity is diluted W times while the noise floor stays, so the
#       regularizer quietly weakens as you add GPUs (and it is a different function to optimize).
#   (2) N = local batch size: the statistic is scaled by B_r instead of N, i.e. by 1/W on average.
#   (3) different A on each rank (torch.randn with the global RNG, seeded per rank for augmentation):
#       the sums being added then belong to different directions, which is meaningless. Seeding
#       with the shared global step keeps A identical AND fresh every step (SIGReg resamples its
#       directions each step; fixing A forever would test only M directions).
#   Also: torch.manual_seed(step) inside the loss "works" but resets the global RNG on every rank to
#   the same state, so all ranks then draw identical dropout masks and augmentations.
# * Gradient scale: with the SUM backward each rank gets W * dS/dproj_r; DDP divides by W. An identity
#   backward (e.g. the detach trick s + (all_reduce(s.detach()) - s.detach())) gives dS/dproj_r
#   and, after DDP, dS/dtheta / W: the SIGReg weight silently shrinks as you add GPUs. A plain
#   in-place dist.all_reduce on the sums also runs without error: autograd does not see it, so it
#   behaves like that identity backward.
# * Communication: 2 * T * M * K floats (e.g. 2 * 4 * 1024 * 17 = 139k floats = 0.56 MB in fp32)
#   per step, independent of batch size and of D; all-gathering the embeddings instead would move
#   W * B * D floats and make every rank recompute the full (T, N, M, K) tensor.
# * Memory: x_t is (T, B, M, K); with B = 256, M = 1024, K = 17 that is 4.5M floats per time step,
#   plus cos and sin copies for backward. Chunk over M if needed; the sums are additive over chunks.
# * Precision: compute x_t and the sums in fp32 even under bf16 autocast: bf16 keeps ~3 significant
#   digits, so an argument near 10 is off by ~0.05 rad, and err is a small difference of O(1) terms.
# * Same pattern elsewhere: VICReg's covariance and variance terms (all-reduce sum x, sum x x^T,
#   count), BatchNorm (ds06), RankMe/effective rank (all-reduce the Gram matrix), any "global batch
#   statistic" loss. Related: ds02 (uneven means), ds04 (gradients through collectives).
# <<< HIDE
