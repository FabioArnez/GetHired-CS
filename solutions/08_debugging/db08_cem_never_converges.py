"""db08 · The CEM Planner That Never Converges (4 bugs)  (medium · 30 min)

Skills: cross-entropy method, sampling-based MPC, (S, H, A) shapes      Similar: PETS, PlaNet, TD-MPC, DINO-WM
Why it matters: CEM and MPPI planners sit on top of most latent world models used for control, and
writing one live is a common robotics / world-model interview task. Their bugs are silent: the planner
always returns a plan, just a bad one, and it is easy to blame the world model instead.

The situation
-------------
`cem_plan(cost_fn, horizon, action_dim, ...)` minimises `cost_fn` over action sequences of shape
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

# >>> HIDE
HINTS = [
    "Wrap cost_fn to record the samples and costs it receives, and run a single iteration. Recompute the "
    "refit by hand from the recording: which samples SHOULD be the elites?",
    "torch.topk returns the LARGEST values by default. For costs you want largest=False.",
    "Print samples.shape and samples[0] in the first iteration: is the noise different at every time "
    "step? A (S, 1, A) tensor broadcasts silently against (H, A).",
    "Look at every line that uses `samples` after the elites are chosen, and at what stops std from "
    "reaching zero.",
]
# <<< HIDE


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
    # >>> SOLUTION
    mean = torch.zeros(horizon, action_dim)
    std = torch.full((horizon, action_dim), init_std)
    for _ in range(n_iters):
        noise = torch.randn(n_samples, horizon, action_dim, generator=generator)  # (S, H, A)
        samples = mean + std * noise  # (H, A) broadcasts over the sample axis
        costs = cost_fn(samples)  # (S,)
        elite_idx = torch.topk(costs, n_elites, largest=False).indices  # lowest costs
        elites = samples[elite_idx]  # (E, H, A)
        mean = elites.mean(dim=0)
        std = elites.std(dim=0).clamp_min(min_std)  # keep exploring
    return mean, std
    # === STUB
    # mean = torch.zeros(horizon, action_dim)
    # std = torch.full((horizon, action_dim), init_std)
    # for _ in range(n_iters):
    #     noise = torch.randn(n_samples, 1, action_dim, generator=generator)
    #     samples = mean + std * noise
    #     costs = cost_fn(samples)
    #     elite_idx = torch.topk(costs, n_elites).indices
    #     elites = samples[elite_idx]
    #     mean = samples.mean(dim=0)
    #     std = elites.std(dim=0)
    # return mean, std
    # <<< SOLUTION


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


# >>> HIDE
# Notes
# -----
# The four bugs
# 1. torch.topk(costs, n_elites) keeps the n_elites LARGEST costs (topk's default): the planner refits
#    to the worst samples and walks uphill; the worst samples are also the most spread out, so the std
#    grows every iteration and the plan diverges (the 1e20 cost).
#    Find it: after one iteration, the elite costs should all be <= the median cost. Fix: largest=False
#    (or costs.argsort()[:n_elites]).
# 2. mean = samples.mean(dim=0): the mean of ALL samples is just the old mean plus noise of size
#    std / sqrt(S). The elites are computed and then ignored, so the mean random-walks ("changes with
#    the seed") instead of moving towards low cost. Find it: recompute one refit by hand from recorded
#    samples and costs; or check that the new mean's cost is below the median sample cost.
#    Fix: elites.mean(dim=0).
# 3. torch.randn(S, 1, A): one noise vector per sample, broadcast over the H time steps, so every
#    sampled sequence is mean + a constant perturbation ("every sequence was constant over time").
#    The search only explores a 2-D subspace of the 10-D action space and cannot reach a time-varying
#    optimum. Nothing crashes because (S, 1, A) * (H, A) broadcasts to (S, H, A). Find it: print
#    samples[0]; assert noise.shape == (S, H, A). Fix: torch.randn(S, H, A).
# 4. std = elites.std(dim=0) with no floor: the elite spread shrinks geometrically (roughly by the
#    elite fraction's quantile each iteration), so after a few iterations the Gaussian is a point mass
#    and the mean freezes wherever it is: premature convergence. Find it: log std.min() per
#    iteration; if it heads to 0 while the best cost is still far from the optimum, the search stopped
#    too early. Fix: .clamp_min(min_std) (other options: momentum/smoothing of mean and std, or adding
#    a little noise each iteration).
#
# Method
# * Instrument the black box: wrap cost_fn to record inputs and outputs, then check ONE iteration
#   against a hand computation. Most planner bugs show up in iteration 1.
# * Toy problems with a known optimum (linear dynamics, quadratic cost) before the real world model.
# * Log per iteration: best cost, elite mean cost, mean |std|. Best cost should fall, std should
#   shrink but stay >= min_std.
#
# Follow-ups
# * CEM vs MPPI: MPPI replaces the hard elite set by softmax(-cost / temperature) weights over all
#   samples; CEM is the limit of a hard threshold. MPPI is smoother, CEM more robust to cost scale.
# * Warm-starting in MPC: execute the first action, shift the mean by one step for the next call
#   (receding horizon), re-initialise the last step.
# * Why diagonal Gaussians struggle here: the cumulative-sum dynamics couple the time steps
#   (ill-conditioned cost), so CEM needs more iterations than on a separable cost; iCEM uses coloured
#   noise and elite reuse for exactly this.
# * Action bounds: clamp samples to the valid range BEFORE evaluating costs, and refit on the clamped
#   samples.
# Related: db05 (the world model a planner would query), db09 (RL-side estimation bugs).
# <<< HIDE
