"""wm12 · MPPI Planner  (medium · 30 min)

Skills: softmax weighting with a temperature, numerically stable exponentials, warm starts     Similar: MPPI (Williams et al.), TD-MPC
Why it matters: MPPI (model predictive path integral control) is CEM's soft cousin: instead of
keeping the top-k samples, every sample gets a weight exp(-cost / temperature). It is the
standard sampling planner in robotics and appears next to CEM in world-model codebases, and
the warm start (reuse the previous plan, shifted by one step) is what makes receding-horizon
planning cheap and consistent.

Problem
-------
dynamics(z, a) -> z_next works on batches (N, D), (N, A) as in wm11, and `rollout_cost`
(given below) returns the terminal cost ||z_H - z_goal||^2 of every candidate, shape (B, S).

1. `mppi_weights(costs, temperature) -> (B, S)`: w = softmax(-(costs - min_cost) / temperature)
   over the samples of each row (min over the row). Rows sum to 1; must not produce NaN even
   for costs in the thousands with a small temperature.
2. `shift_plan(plan) -> (B, H, A)`: warm start for the next control step: drop the first action
   (it has been executed), move the others one step earlier, and append a ZERO action.
3. `mppi_plan(dynamics, z0, z_goal, horizon, action_dim, n_samples=300, n_iters=10,
   noise_std=1.0, temperature=0.5, init_mean=None, action_low=None, action_high=None,
   generator=None) -> (B, H, A)`, without gradients:
     mean = init_mean or zeros (B, H, A). Repeat n_iters times:
       candidates = mean + noise_std * torch.randn(B, S, H, A, generator=generator), clamped to
       the bounds when given; candidates[:, 0] = mean;
       costs = rollout_cost(dynamics, z0, z_goal, candidates)  (call it - tests intercept it);
       w = mppi_weights(costs, temperature);  mean = sum over samples of w * candidates.
     The noise std stays fixed (standard MPPI). Return the final mean.

Examples
--------
    mppi_weights([[0., 1., 2.]], 1.0)     -> [[0.665, 0.245, 0.090]]
    mppi_weights([[1000., 1001.]], 0.01)  -> [[1.0, 0.0]]          (naive exp underflows to 0/0)
    temperature -> 0: the plan becomes the best sample; temperature -> inf: the plain average
    shift_plan([[[1.], [2.], [3.]]])      -> [[[2.], [3.], [0.]]]

Shapes
------
    candidates (B, S, H, A) -> costs, weights (B, S) -> mean (B, H, A)

Aim for
-------
Weighted average by broadcasting: (w[:, :, None, None] * candidates).sum(1). No loops over
samples or environments.
"""

from __future__ import annotations

from typing import Callable

import torch

Dynamics = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]


def rollout_cost(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, candidates: torch.Tensor) -> torch.Tensor:
    """Given (wm11). candidates (B, S, H, A) -> terminal cost ||z_H - z_goal||^2, shape (B, S)."""
    B, S, H, A = candidates.shape
    z = z0[:, None].expand(B, S, z0.shape[-1]).reshape(B * S, -1)
    for t in range(H):
        z = dynamics(z, candidates[:, :, t].reshape(B * S, A))
    return (z.view(B, S, -1) - z_goal[:, None]).pow(2).sum(dim=-1)


def mppi_weights(costs: torch.Tensor, temperature: float) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def shift_plan(plan: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


@torch.no_grad()
def mppi_plan(
    dynamics: Dynamics,
    z0: torch.Tensor,
    z_goal: torch.Tensor,
    horizon: int,
    action_dim: int,
    n_samples: int = 300,
    n_iters: int = 10,
    noise_std: float = 1.0,
    temperature: float = 0.5,
    init_mean: torch.Tensor | None = None,
    action_low: float | None = None,
    action_high: float | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
