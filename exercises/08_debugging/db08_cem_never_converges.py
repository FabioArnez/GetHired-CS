"""db08 · The CEM Planner That Never Converges (4 bugs)  (medium · 30 min)

Skills: cross-entropy method, sampling-based MPC, (S, H, A) shapes      Similar: PETS, PlaNet, TD-MPC, DINO-WM
Why it matters: CEM and MPPI planners sit on top of most latent world models used for control, and
writing one live is a common robotics / world-model interview task. Their bugs are silent: the planner
always returns a plan, just a bad one, and it is easy to blame the world model instead.

The situation
-------------
`cem_plan(cost_fn, horizon, action_dim, ...)` minimizes `cost_fn` over action sequences of shape
(H, A) = (horizon, action_dim) with the cross-entropy method:

  1. Start from a diagonal Gaussian: mean 0 and std init_std for every time step and action dim (H, A).
  2. Each iteration: draw noise = torch.randn(S, H, A, generator=generator), independent for every
     sample, time step and action dim; samples = mean + std * noise, (S, H, A);
     costs = cost_fn(samples), (S,).
  3. Keep the n_elites samples with the LOWEST cost and refit the Gaussian to them: mean = elite mean,
     std = elite std (torch.std, per time step and action dim), floored at min_std so the search keeps
     exploring.
  4. After n_iters iterations return (mean, std), both (H, A); mean is the plan.

It is tested on toy dynamics z_{t+1} = z_t + a_t with waypoints g_1 .. g_H and cost
sum_t ||z_t - g_t||^2, whose unique optimum a*_t = g_{t+1} - g_t (with g_0 = z_0) has cost 0.

Observed: the planner never converges. On the toy problem the all-zero plan costs about 10 to 20, but
the returned plan costs more than 1e20, and the sampling std GROWS at every iteration instead of
shrinking. When a colleague plotted the sampled action sequences, every sequence was constant over
time. There are exactly 4 bugs; fixing one can reveal the symptoms of another (for example a std that
collapses to zero and freezes the plan far from the optimum).

What the tests check
--------------------
  * One iteration, checked exactly: the refit uses the n_elites lowest-cost samples, std floored at min_std.
  * The sampled noise is independent across time steps; the returned std is never below min_std.
  * On the toy problem the plan reaches the known optimum, and the best cost improves over iterations.

Shapes
------
    mean, std (H, A)   noise, samples (S, H, A)   costs (S,)   elites (n_elites, H, A)
"""

from __future__ import annotations

from typing import Callable

import torch


def cem_plan(
    cost_fn: Callable[[torch.Tensor], torch.Tensor],
    horizon: int,
    action_dim: int,
    n_samples: int = 400,
    n_elites: int = 40,
    n_iters: int = 40,
    init_std: float = 1.0,
    min_std: float = 0.1,
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    mean = torch.zeros(horizon, action_dim)
    std = torch.full((horizon, action_dim), init_std)
    for _ in range(n_iters):
        noise = torch.randn(n_samples, 1, action_dim, generator=generator)
        samples = mean + std * noise
        costs = cost_fn(samples)
        elite_idx = torch.topk(costs, n_elites).indices
        elites = samples[elite_idx]
        mean = samples.mean(dim=0)
        std = elites.std(dim=0)
    return mean, std


def waypoint_problem(horizon: int = 5, action_dim: int = 2, seed: int = 0):
    """Toy dynamics z_{t+1} = z_t + a_t. Returns (cost_fn, optimal_actions)."""
    g = torch.Generator().manual_seed(seed)
    a_star = torch.randn(horizon, action_dim, generator=g)
    z0 = torch.randn(action_dim, generator=g)
    goals = z0 + a_star.cumsum(dim=0)  # g_1 .. g_H

    def cost_fn(actions: torch.Tensor) -> torch.Tensor:  # (..., H, A) -> (...)
        z = z0 + actions.cumsum(dim=-2)  # z_1 .. z_H
        return ((z - goals) ** 2).sum(dim=(-1, -2))

    return cost_fn, a_star
