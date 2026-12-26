"""wm03 · SIGReg: The Sliced Epps–Pulley Regulariser  (hard · 35 min)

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


def sigreg(
    proj: torch.Tensor,
    num_proj: int = 1024,
    generator: torch.Generator | None = None,
    t_max: float = 3.0,
    n_points: int = 17,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
