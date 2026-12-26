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

# >>> HIDE
HINTS = [
    "softmax is shift-invariant, so subtracting the row minimum changes nothing mathematically - it only "
    "keeps exp() in range. torch.softmax(-(costs - costs.min(1, keepdim=True).values) / temperature, dim=1).",
    "shift_plan: torch.cat([plan[:, 1:], torch.zeros_like(plan[:, :1])], dim=1).",
    "mppi_plan is wm11's loop with the elite step replaced by mean = (w[:, :, None, None] * candidates).sum(dim=1), "
    "and no std update.",
]
# <<< HIDE


def rollout_cost(dynamics: Dynamics, z0: torch.Tensor, z_goal: torch.Tensor, candidates: torch.Tensor) -> torch.Tensor:
    """Given (wm11). candidates (B, S, H, A) -> terminal cost ||z_H - z_goal||^2, shape (B, S)."""
    B, S, H, A = candidates.shape
    z = z0[:, None].expand(B, S, z0.shape[-1]).reshape(B * S, -1)
    for t in range(H):
        z = dynamics(z, candidates[:, :, t].reshape(B * S, A))
    return (z.view(B, S, -1) - z_goal[:, None]).pow(2).sum(dim=-1)


def mppi_weights(costs: torch.Tensor, temperature: float) -> torch.Tensor:
    # >>> SOLUTION
    shifted = costs - costs.min(dim=1, keepdim=True).values  # best sample -> 0, others > 0
    return torch.softmax(-shifted / temperature, dim=1)  # exp(-cost / T), normalised per row
    # <<< SOLUTION


def shift_plan(plan: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return torch.cat([plan[:, 1:], torch.zeros_like(plan[:, :1])], dim=1)
    # <<< SOLUTION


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
    # >>> SOLUTION
    B, H, A, S = z0.shape[0], horizon, action_dim, n_samples
    if init_mean is None:
        mean = torch.zeros(B, H, A, dtype=z0.dtype, device=z0.device)
    else:
        mean = init_mean.clone()
    for _ in range(n_iters):
        noise = torch.randn(B, S, H, A, generator=generator, dtype=z0.dtype, device=z0.device)
        candidates = mean[:, None] + noise_std * noise
        if action_low is not None or action_high is not None:
            candidates = candidates.clamp(min=action_low, max=action_high)
        candidates[:, 0] = mean
        costs = rollout_cost(dynamics, z0, z_goal, candidates)  # (B, S)
        w = mppi_weights(costs, temperature)  # (B, S), rows sum to 1
        mean = (w[:, :, None, None] * candidates).sum(dim=1)  # soft, cost-weighted average
    return mean
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Where the weights come from: MPPI solves a KL-regularised control problem. The optimal
#   distribution over trajectories is q*(tau) proportional to p(tau) exp(-C(tau) / lambda),
#   where p is the sampling distribution; the new mean is the q*-expectation of the actions,
#   estimated by self-normalised importance sampling - exactly softmax(-C / lambda) weights.
#   lambda (the temperature) trades exploitation (small: trust the best sample) against
#   averaging (large: smooth, but biased towards the sampling mean).
# * CEM vs MPPI: CEM uses hard 0/1 weights on the top-k and refits mean AND std; MPPI uses soft
#   weights on all samples (the stable-worldmodel MPPI solver can also restrict to the top-k first)
#   and usually keeps the std fixed. Both are zeroth-order and need no model gradients.
# * Effective sample size: ESS = 1 / sum(w^2). If ESS ~ 1 the temperature is too low for the cost
#   scale (MPPI degenerates to "pick the best sample"); normalising costs per iteration, or
#   adapting the temperature to hit a target ESS, makes the planner scale-free.
# * Numerical stability: exp(-cost / T) with cost = 1000, T = 0.01 underflows to 0 for every
#   sample and the normalisation gives 0 / 0 = NaN; subtracting the minimum (softmax does it too,
#   internally) keeps the best weight at exp(0) = 1.
# * Warm start: after executing a_0, the remaining plan [a_1, ..., a_{H-1}] is still a good guess
#   for the next step (exactly optimal if the model is right and the goal was reachable), so
#   shifting it saves iterations: candidate 0 already has a low cost at iteration 0. Some
#   implementations repeat the last action instead of appending zeros; zeros match the
#   stable-worldmodel initialisation. Warm starting does not cure the terminal-cost degeneracy
#   of wm11 by itself: with a fixed noise std, each replan still re-randomises the directions
#   the cost cannot see, so executing only a_0 of an under-determined plan still wanders.
# * Pitfalls: weighting with +cost (maximises cost); normalising over the wrong axis (over
#   environments instead of samples); forgetting candidate 0 = mean (the current plan may be
#   lost to noise); the weights should not carry gradients (the planner runs under no_grad).
# * Follow-ups: "Smoother actions?" (coloured / low-pass noise, or filter the mean); "Where does
#   the planner exploit the model?" (it happily finds action sequences where the world model is
#   wrong but optimistic - penalise epistemic uncertainty, wm14); "Constraints?" (wm13).
# <<< HIDE
