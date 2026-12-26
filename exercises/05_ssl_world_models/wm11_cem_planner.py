"""wm11 · CEM Planner in Latent Space  (hard · 40 min)

Skills: batched sampling, topk + gather, moment refitting, receding-horizon MPC     Similar: PlaNet, TD-MPC, LeWM planning
Why it matters: the cross-entropy method (CEM) is a default planner for latent world models
(PlaNet; TD-MPC uses a CEM/MPPI hybrid; LeWM is evaluated with CEM): sample action
sequences, imagine their outcomes with the world model, keep the best, refit, repeat, then
execute the first action and replan. Writing it batched over environments, with the
"candidate 0 = current mean" and std-floor details, is a classic world-model coding question.

Problem
-------
dynamics(z, a) -> z_next is a latent world model on batches: z (N, D), a (N, A) -> (N, D).

1. `rollout_cost(dynamics, z0, z_goal, candidates) -> (B, S)`: z0, z_goal (B, D); candidates
   (B, S, H, A) = S action sequences of length H per environment. Roll every sequence out from
   its environment's z0 (flatten B and S into one batch of B * S for the dynamics calls) and
   return the squared L2 distance between the LAST predicted latent z_H and z_goal.
2. `cem_plan(dynamics, z0, z_goal, horizon, action_dim, n_samples=300, n_elites=30,
   n_iters=30, init_std=1.0, min_std=1e-3, action_low=None, action_high=None,
   init_mean=None, generator=None) -> (B, H, A)`, without gradients:
     mean = init_mean or zeros (B, H, A); std = init_std everywhere.
     Repeat n_iters times:
       a. candidates = mean + std * noise, noise = torch.randn(B, S, H, A, generator=generator);
          clamp to [action_low, action_high] when given (either bound may be None);
       b. candidates[:, 0] = mean (the current mean is always evaluated);
       c. costs = rollout_cost(dynamics, z0, z_goal, candidates)  (call THIS function - the tests
          intercept it);
       d. elites = the n_elites candidates with the SMALLEST cost, per environment;
       e. mean = elites.mean over the elites; std = elites.std over the elites, floored at min_std.
     Return the final mean (the plan).
3. `mpc_step(dynamics, z0, z_goal, horizon, action_dim, **cem_kwargs) -> (B, A)`: plan with
   cem_plan and return only the FIRST action of the plan (receding-horizon MPC).

Examples
--------
    dynamics = lambda z, a: z + a, z0 = 0, z_goal = (6, 0), horizon 5, actions in [-1, 1]:
        the goal is out of reach; the best plan pushes x at full throttle,
        plan[:, :, 0] ~ 1 at every step, final cost ~ (6 - 5)^2 = 1
    reachable goal (e.g. (1.5, -2) from (0.5, 0.5), no bounds) -> final cost ~ 0

Shapes
------
    candidates (B, S, H, A) -> costs (B, S) -> elite indices (B, K) -> elites (B, K, H, A)
    -> mean, std (B, H, A)

Aim for
-------
No loops over environments or samples; only over CEM iterations and time steps.
Defaults match a common PushT setting: 300 samples, 30 elites, 30 iterations, horizon 5.
"""

from __future__ import annotations

from typing import Callable

import torch

Dynamics = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]


def rollout_cost(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, candidates: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


@torch.no_grad()
def cem_plan(
    dynamics: Dynamics,
    z0: torch.Tensor,
    z_goal: torch.Tensor,
    horizon: int,
    action_dim: int,
    n_samples: int = 300,
    n_elites: int = 30,
    n_iters: int = 30,
    init_std: float = 1.0,
    min_std: float = 1e-3,
    action_low: float | None = None,
    action_high: float | None = None,
    init_mean: torch.Tensor | None = None,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def mpc_step(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, horizon: int, action_dim: int, **cem_kwargs) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
