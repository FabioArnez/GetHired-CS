"""wm03 · SIGReg: The Sliced Epps–Pulley Regularizer  (hard · 35 min)

Skills: random projections, empirical characteristic functions, quadrature, broadcasting   Similar: LeJEPA, LeWM
Why it matters: SIGReg is the anti-collapse term of LeJEPA and LeWorldModel (LeWM): it lets a
JEPA train end to end with no EMA target and no stop-gradient. Implementing its forward pass
from a blank file, then explaining the x N factor and what breaks under DDP, is a natural
live-coding question in world-model labs.

Problem
-------
Implement `sigreg(proj, num_proj=1024, generator=None, t_max=3.0, n_points=17)` returning a
0-dim tensor, following the LeWM reference module exactly:

  * proj: (T, B, D) embeddings, one batch of B samples per time step. A 2-D input (B, D) is
    treated as T = 1.
  * Random directions: FIRST draw
        A = torch.randn(D, num_proj, generator=generator, device=proj.device, dtype=proj.dtype)
    (exactly this call, so the tests can reproduce A), then scale every COLUMN to unit L2
    norm. New directions are drawn on every call (nothing is cached).
  * Quadrature grid: t = linspace(0, t_max, n_points), dt = t_max / (n_points - 1).
    phi(t) = exp(-t^2 / 2) (the characteristic function of N(0, 1)).
    Weights: 2 * dt everywhere, dt at the two endpoints, then multiplied by phi(t).
  * x_t = (proj @ A)[..., None] * t, shape (T, B, M, K) with M = num_proj, K = n_points.
  * Empirical characteristic function over the BATCH axis:
        err = (mean_B cos(x_t) - phi(t))^2 + (mean_B sin(x_t))^2        -> (T, M, K)
  * statistic = (err @ weights) * B                                     -> (T, M)
  * Return statistic.mean() (average over time steps and projections).

Examples
--------
    proj = torch.randn(1, 512, 16)          -> about 1 (the N(0, I) target: small)
    proj = torch.ones(1, 512, 16)           -> several hundred (complete collapse: huge)
    proj = 3 * torch.randn(1, 512, 16)      -> large (wrong scale)
    rank-1 embeddings in D = 16             -> large (dimensional collapse)

Shapes
------
    proj (T, B, D) @ A (D, M) -> (T, B, M) -> x_t (T, B, M, K) -> err (T, M, K) -> stat (T, M) -> ()

Aim for
-------
No Python loops; everything differentiable w.r.t. proj. Be ready to say what the statistic
estimates, why it is multiplied by B, and what changes under DDP.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Work in steps and write the shape after each: A (D, M) with unit columns -> proj @ A is (T, B, M): "
    "the B samples projected on M random directions.",
    "Build t, phi = exp(-t^2 / 2) and the weights (2 dt inside, dt at the endpoints, times phi) as 1-D "
    "tensors of length K. x_t = (proj @ A).unsqueeze(-1) * t broadcasts to (T, B, M, K).",
    "The batch axis of x_t is dim -3: err = (x_t.cos().mean(-3) - phi) ** 2 + x_t.sin().mean(-3) ** 2 "
    "is (T, M, K); (err @ weights) sums over K; multiply by B and take .mean().",
]
# <<< HIDE


def sigreg(
    proj: torch.Tensor,
    num_proj: int = 1024,
    generator: torch.Generator | None = None,
    t_max: float = 3.0,
    n_points: int = 17,
) -> torch.Tensor:
    # >>> SOLUTION
    if proj.dim() == 2:  # (B, D) -> (1, B, D)
        proj = proj.unsqueeze(0)
    B, D = proj.shape[-2], proj.shape[-1]

    # Random unit directions (Cramér-Wold: a distribution is determined by its 1-D projections).
    A = torch.randn(D, num_proj, generator=generator, device=proj.device, dtype=proj.dtype)
    A = A / A.norm(p=2, dim=0, keepdim=True)

    # Quadrature on [0, t_max]. The integrand is even in t, so the integral over [-t_max, t_max]
    # is twice the one over [0, t_max]: trapezoid weights (dt, halved at the ends) times 2.
    t = torch.linspace(0.0, t_max, n_points, device=proj.device, dtype=proj.dtype)
    dt = t_max / (n_points - 1)
    phi = torch.exp(-0.5 * t.square())  # characteristic function of N(0, 1), also the weight window
    weights = torch.full((n_points,), 2 * dt, device=proj.device, dtype=proj.dtype)
    weights[0] = weights[-1] = dt
    weights = weights * phi

    x_t = (proj @ A).unsqueeze(-1) * t  # (T, B, M, K)
    # |ECF(t) - phi(t)|^2 with ECF(t) = mean_b exp(i t x_b) = mean cos + i mean sin (phi is real).
    err = (x_t.cos().mean(dim=-3) - phi).square() + x_t.sin().mean(dim=-3).square()  # (T, M, K)
    statistic = (err @ weights) * B  # (T, M): Epps-Pulley statistic per time step and direction
    return statistic.mean()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * What it computes: for each random unit direction a, the 1-D sample {a . z_b} is compared
#   with N(0, 1) through the Epps-Pulley statistic
#       EP = B * integral |ECF(t) - phi(t)|^2 w(t) dt,   w(t) = phi(t) = exp(-t^2 / 2),
#   i.e. a weighted L2 distance between the empirical and the target characteristic functions.
#   By Cramér-Wold, if every 1-D projection is N(0, 1) the joint distribution is N(0, I); the
#   random directions make it a stochastic ("sketched") estimate of that joint test.
# * Why "x B": under H0 (Gaussian samples) E|ECF(t) - phi(t)|^2 = (1 - phi(t)^2) / B, so B * EP
#   is O(1) regardless of batch size (about 1 here) - it is a test statistic. Collapsed or
#   mis-scaled inputs make |ECF - phi|^2 = O(1), so the statistic grows like B. Practical
#   consequence: the regularizer's scale, and hence the best lambda, depends on B.
# * Why characteristic functions instead of moments: bounded integrands (cos, sin) give bounded,
#   smooth gradients even for heavy-tailed or collapsed embeddings, and the statistic sees ALL
#   moments, not only the first two (compare VICReg, wm02).
# * Cost: O(T B D M) for the projection plus O(T B M K) for the cos/sin; memory O(T B M K)
#   (M = 1024, K = 17 is about 17k floats per sample per time step). Chunk over directions if
#   memory is tight; fewer directions = noisier but unbiased gradient.
# * Pitfalls: normalizing rows of A instead of columns; averaging over the wrong axis (the mean
#   must be over the SAMPLES, dim -3, not over directions); forgetting the endpoint halving or
#   the phi factor in the weights; reusing one fixed A (the model can hide collapse in the
#   directions it never sees); forgetting x B.
# * Exact collapse (all rows identical) is a fixed point of gradient descent for ANY loss that
#   treats samples symmetrically: every row gets the same gradient. Real networks break the
#   symmetry because different inputs produce different rows; in the tests we add tiny noise.
# * DDP (the follow-up you should expect): the statistic is a SQUARED MEAN over samples, not a
#   sum of per-sample terms, so per-rank statistics averaged by DDP are NOT the global
#   statistic (each would use a small local B). Correct version: (1) every rank must use the
#   SAME directions A (seed the generator identically on all ranks, e.g. with the global step,
#   or broadcast A); (2) all_reduce the per-rank SUMS of cos and sin (or the means with AVG)
#   before subtracting phi and squaring, using a differentiable collective such as
#   torch.distributed.nn.functional.all_reduce so gradients flow back to every rank;
#   (3) multiply by the GLOBAL batch size. The LeWM module is documented as single-GPU.
#   Drill it in ds05 (DDP-Correct SIGReg).
# * A variational view: SIGReg is a sliced divergence between the embedding marginal
#   and an isotropic Gaussian - structurally the role of the complexity (prior-matching) term in
#   a variational free energy; the per-time-step version regularizes each frame's marginal.
# * Follow-ups: "Why t in [0, 3]?" (phi(3) ~ 0.011: the weighted integrand is negligible beyond);
#   "Which inputs give a small value?" (any batch whose projections look N(0, 1), e.g. whitened
#   embeddings); "Per time step or flattened over B*T?" -> wm08.
# <<< HIDE
