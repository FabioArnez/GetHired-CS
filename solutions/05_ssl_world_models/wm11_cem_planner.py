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

# >>> HIDE
HINTS = [
    "rollout_cost: z = z0[:, None].expand(B, S, D).reshape(B * S, D); loop over t with "
    "candidates[:, :, t].reshape(B * S, A); finally view back to (B, S, D) and compare with z_goal[:, None].",
    "Sampling: mean[:, None] + std[:, None] * torch.randn(B, S, H, A, generator=generator) broadcasts "
    "(B, 1, H, A) against (B, S, H, A). Clamp with candidates.clamp(min=action_low, max=action_high).",
    "Elites: idx = torch.topk(costs, n_elites, dim=1, largest=False).indices is (B, K); "
    "torch.gather(candidates, 1, idx[:, :, None, None].expand(-1, -1, H, A)) gives (B, K, H, A). "
    "Refit: mean = elites.mean(1); std = elites.std(1).clamp_min(min_std).",
]
# <<< HIDE


def rollout_cost(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, candidates: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    B, S, H, A = candidates.shape
    D = z0.shape[-1]
    z = z0[:, None].expand(B, S, D).reshape(B * S, D)  # every sample starts from its env's z0
    for t in range(H):
        z = dynamics(z, candidates[:, :, t].reshape(B * S, A))
    z = z.view(B, S, D)
    return (z - z_goal[:, None]).pow(2).sum(dim=-1)  # terminal cost only, (B, S)
    # <<< SOLUTION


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
    # >>> SOLUTION
    B, H, A, S = z0.shape[0], horizon, action_dim, n_samples
    if init_mean is None:
        mean = torch.zeros(B, H, A, dtype=z0.dtype, device=z0.device)
    else:
        mean = init_mean.clone()
    std = torch.full_like(mean, init_std)

    for _ in range(n_iters):
        noise = torch.randn(B, S, H, A, generator=generator, dtype=z0.dtype, device=z0.device)
        candidates = mean[:, None] + std[:, None] * noise  # (B, S, H, A)
        if action_low is not None or action_high is not None:
            candidates = candidates.clamp(min=action_low, max=action_high)
        candidates[:, 0] = mean  # elitism: never lose the current best guess

        costs = rollout_cost(dynamics, z0, z_goal, candidates)  # (B, S)
        idx = torch.topk(costs, n_elites, dim=1, largest=False).indices  # (B, K) smallest costs
        elites = torch.gather(candidates, 1, idx[:, :, None, None].expand(-1, -1, H, A))  # (B, K, H, A)

        mean = elites.mean(dim=1)
        std = elites.std(dim=1).clamp_min(min_std)  # floor: keep exploring, avoid std = 0
    return mean
    # <<< SOLUTION


def mpc_step(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, horizon: int, action_dim: int, **cem_kwargs) -> torch.Tensor:
    # >>> SOLUTION
    plan = cem_plan(dynamics, z0, z_goal, horizon, action_dim, **cem_kwargs)  # (B, H, A)
    return plan[:, 0]  # execute only the first action, then replan at the next step
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: n_iters * H sequential dynamics calls, each on B * S latents. With the PushT-style
#   defaults (300 samples, 30 iterations, horizon 5) that is 150 world-model calls per executed
#   action - this is why planning speed dominates evaluation time, and why the latent (not
#   pixel) space matters. Memory: O(B S H A) for candidates plus the model activations.
# * What CEM is doing: a zeroth-order optimiser. Refitting a Gaussian to the elites is maximum
#   likelihood on the top quantile (minimising a KL to the elite distribution). It needs no
#   gradients through the world model, handles non-smooth costs and bounds, and parallelises
#   over samples; it struggles in high-dimensional action spaces (long horizons x action_dim).
# * Details interviewers check:
#     - candidate 0 = mean: guarantees the current plan is evaluated (monotone-ish progress);
#     - topk(largest=False): we MINIMISE cost - largest=True silently maximises it;
#     - gather with a (B, K, 1, 1)-expanded index, not candidates[:, idx] (wrong shape);
#     - std floor (min_std): without it std can reach 0 and CEM stops exploring for good;
#     - the returned plan is the MEAN, not the best sample (smoother, less noise-exploiting).
#       In the stable-worldmodel CEM solver the tensor called "var" actually holds this std.
# * Receding horizon (MPC): execute plan[:, 0], observe the real next state, encode it, replan.
#   Closing the loop corrects model errors (wm10) and disturbances. Warm-start the next plan
#   with the previous one shifted by one step (wm12). Replanning every step is expensive, so
#   evaluation code often executes several planned actions first: stable-worldmodel has a
#   `receding_horizon` setting (steps executed before replanning), and the LeWM PushT eval
#   config executes the whole 5-step plan, each action repeated for 5 frames (frameskip).
# * Terminal-only cost is degenerate when H * A > D: many action sequences reach the same z_H
#   (for z' = z + a only the SUM of the actions matters). CEM then leaves the split across time
#   steps undetermined - the elite std stays large along those directions - so the plan's first
#   action is noisy and, on average, only ~1/H of the needed move. Executing just that action
#   and replanning makes the agent wander (try it: horizon 5 in the closed-loop test). Fixes:
#   execute the whole plan before replanning (as the LeWM PushT eval does), add a running cost
#   (sum over t of ||z_t - z_goal||^2) or an action-magnitude cost, or warm-start (wm12).
# * Variants: iCEM (coloured noise, keep a fraction of elites across iterations, shrink the
#   population), MPPI (soft weights instead of hard elites, wm12), gradient-based planning
#   (back-propagate the cost through the rollout, wm10's differentiable rollout),
#   constraints (wm13).
# * Multi-GPU: split the S samples across devices, all_gather the costs (or do the topk locally
#   and merge), broadcast the new mean and std - the loop is cheap to distribute.
# <<< HIDE
