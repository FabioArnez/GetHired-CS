"""wm13 · Constrained Planning: Penalty, Rejection, Augmented Lagrangian  (hard · 40 min)

Skills: turning constraints into costs, feasibility-first ranking, dual ascent       Similar: stable-worldmodel LagrangianSolver, safe MPC
Why it matters: real planners must respect constraints (obstacles, joint limits, no-fly zones).
With a sampling planner there are three standard ways to do it, each with a failure mode an
interviewer will ask about: a fixed penalty (how big?), rejecting infeasible samples (what if
none are feasible?), and an augmented Lagrangian (multipliers that learn how much each
constraint matters). This exercise isolates the constraint handling: the CEM is given.

Problem
-------
A 2-D point mass in latent space: z_{t+1} = z_t + a_t, actions in [-1, 1]^2, horizon H = 8.
z0, goal: (B, 2); center: (2,); radius: float.
Given helpers (below): `rollout_states`; `task_cost` = terminal distance^2 + 0.05 * sum ||a_t||^2
(the effort term makes detours cost something); `disk_constraint` c_t = radius - ||z_t - center||
for every predicted state t = 1..H (feasible iff c_t <= 0 for all t); `cem(cost_fn, ...) ->
(mean, best)` minimizing cost_fn(candidates (B, S, H, 2)) -> (B, S); `plan_unconstrained`.
Write the three constrained planners. Each builds a cost_fn and calls `cem` (the tests intercept
it), passing on `horizon`, `generator` and **cem_kwargs.

1. `plan_penalty(z0, goal, center, radius, weight=100.0, horizon=8, generator=None, **cem_kwargs)`:
       cost = task_cost + weight * sum_t relu(c_t)^2 ;  return the CEM mean (B, H, 2).
2. `plan_rejection(z0, goal, center, radius, horizon=8, generator=None, **cem_kwargs)`:
   rank feasible samples by task cost and put every infeasible sample after all feasible ones:
       key = task_cost                        if max_t c_t <= 0
       key = 1e6 + sum_t relu(c_t)            otherwise (least-violating first)
   Return the CEM's `best` candidate (B, H, 2), not the mean (see the Notes).
3. `plan_auglag(z0, goal, center, radius, n_outer=6, rho_init=1.0, rho_scale=2.0,
   rho_max=1e4, horizon=8, generator=None, **cem_kwargs) -> (plan, lam, history)`:
   multipliers lam (B, H) start at 0, rho = rho_init, plan = None. For each outer step:
       L = task_cost + sum_t lam_t * c_t + rho * sum_t relu(c_t)^2     (lam broadcast over samples)
       plan = CEM mean minimizing L, warm-started with init_mean=plan;
       c = constraint values of the plan (B, H);
       history.append({"lam": lam, "c": c, "rho": rho})     (lam and rho USED in this step)
       lam = max(0, lam + rho * c);  rho = min(rho_max, rho * rho_scale)
   Return the last plan, the final lam and the history list.

Examples
--------
    start (0, 0), goal (4, 0), disk center (2, 0), radius 0.8, H = 8:
        plan_unconstrained -> straight line, states (0.5, 0), (1, 0), ... pass through the disk
        all three constrained planners -> a detour above or below the disk, ending near (4, 0)

Shapes
------
    candidates (B, S, H, 2) -> states (B, S, H, 2) -> c (B, S, H), task (B, S) -> cost (B, S)
    plan (B, H, 2), lam (B, H)

Aim for
-------
Vectorized cost functions (no loops over samples or time). Know when each method fails.
"""

from __future__ import annotations

from typing import Callable

import torch

CostFn = Callable[[torch.Tensor], torch.Tensor]


def rollout_states(z0: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
    """Given. z0 (B, 2), actions (B, S, H, 2) -> states z_1..z_H, shape (B, S, H, 2)."""
    return z0[:, None, None] + actions.cumsum(dim=2)


def task_cost(states: torch.Tensor, actions: torch.Tensor, goal: torch.Tensor, effort: float = 0.05) -> torch.Tensor:
    """Given. Terminal squared distance to the goal (B, 2) plus an action effort (which makes detours
    cost something, so the constraint is active). -> (B, S)."""
    terminal = (states[:, :, -1] - goal[:, None]).pow(2).sum(-1)
    return terminal + effort * actions.pow(2).sum(dim=(-2, -1))


def disk_constraint(states: torch.Tensor, center: torch.Tensor, radius: float) -> torch.Tensor:
    """Given. c_t = radius - ||z_t - center|| per state; feasible iff c <= 0. -> (B, S, H)."""
    return radius - (states - center).norm(dim=-1)


@torch.no_grad()
def cem(
    cost_fn: CostFn,
    batch_size: int,
    horizon: int,
    action_dim: int = 2,
    n_samples: int = 300,
    n_elites: int = 30,
    n_iters: int = 30,
    init_std: float = 1.0,
    min_std: float = 1e-3,
    action_low: float = -1.0,
    action_high: float = 1.0,
    init_mean: torch.Tensor | None = None,
    generator: torch.Generator | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Given (wm11). Returns (mean, best): the final CEM mean and the lowest-cost candidate of the
    last iteration, both (B, H, A)."""
    B, H, A = batch_size, horizon, action_dim
    mean = torch.zeros(B, H, A) if init_mean is None else init_mean.clone()
    std = torch.full_like(mean, init_std)
    for _ in range(n_iters):
        cand = mean[:, None] + std[:, None] * torch.randn(B, n_samples, H, A, generator=generator)
        cand = cand.clamp(action_low, action_high)
        cand[:, 0] = mean
        cost = cost_fn(cand)  # (B, S)
        idx = torch.topk(cost, n_elites, dim=1, largest=False).indices
        elites = torch.gather(cand, 1, idx[:, :, None, None].expand(-1, -1, H, A))
        best = elites[:, 0]  # topk returns sorted values: index 0 is the lowest cost
        mean, std = elites.mean(dim=1), elites.std(dim=1).clamp_min(min_std)
    return mean, best


def plan_unconstrained(z0: torch.Tensor, goal: torch.Tensor, horizon: int = 8, generator=None, **cem_kwargs) -> torch.Tensor:
    """Given. Ignores the obstacle."""

    def cost_fn(cand: torch.Tensor) -> torch.Tensor:
        return task_cost(rollout_states(z0, cand), cand, goal)

    return cem(cost_fn, z0.shape[0], horizon, generator=generator, **cem_kwargs)[0]


# >>> HIDE
HINTS = [
    "Each planner is a closure: def cost_fn(cand): states = rollout_states(z0, cand); c = disk_constraint(states, "
    "center, radius) -> (B, S, H); task = task_cost(states, cand, goal) -> (B, S); return some combination.",
    "Penalty: task + weight * torch.relu(c).pow(2).sum(-1). Rejection: feasible = (c <= 0).all(-1); "
    "torch.where(feasible, task, 1e6 + torch.relu(c).sum(-1)); return cem(...)[1] (the best sample).",
    "Aug. Lagrangian: inside cost_fn use (lam[:, None, :] * c).sum(-1) + rho * torch.relu(c).pow(2).sum(-1). "
    "After each CEM call: c_plan = disk_constraint(rollout_states(z0, plan[:, None]), center, radius)[:, 0] "
    "(B, H); lam = (lam + rho * c_plan).clamp_min(0); rho = min(rho_max, rho * rho_scale).",
]
# <<< HIDE


def plan_penalty(
    z0: torch.Tensor, goal: torch.Tensor, center: torch.Tensor, radius: float, weight: float = 100.0,
    horizon: int = 8, generator=None, **cem_kwargs,
) -> torch.Tensor:
    # >>> SOLUTION
    def cost_fn(cand: torch.Tensor) -> torch.Tensor:
        states = rollout_states(z0, cand)
        c = disk_constraint(states, center, radius)  # (B, S, H)
        return task_cost(states, cand, goal) + weight * torch.relu(c).pow(2).sum(dim=-1)

    return cem(cost_fn, z0.shape[0], horizon, generator=generator, **cem_kwargs)[0]
    # <<< SOLUTION


def plan_rejection(
    z0: torch.Tensor, goal: torch.Tensor, center: torch.Tensor, radius: float,
    horizon: int = 8, generator=None, **cem_kwargs,
) -> torch.Tensor:
    # >>> SOLUTION
    def cost_fn(cand: torch.Tensor) -> torch.Tensor:
        states = rollout_states(z0, cand)
        c = disk_constraint(states, center, radius)
        feasible = (c <= 0).all(dim=-1)  # (B, S)
        violation = torch.relu(c).sum(dim=-1)
        # Feasibility first: any feasible sample beats any infeasible one; infeasible samples are
        # ordered by how much they violate, so CEM can still climb out of an all-infeasible start.
        return torch.where(feasible, task_cost(states, cand, goal), 1e6 + violation)

    _, best = cem(cost_fn, z0.shape[0], horizon, generator=generator, **cem_kwargs)
    return best  # a sample that was actually checked; the mean of feasible samples may be infeasible
    # <<< SOLUTION


def plan_auglag(
    z0: torch.Tensor, goal: torch.Tensor, center: torch.Tensor, radius: float, n_outer: int = 6,
    rho_init: float = 1.0, rho_scale: float = 2.0, rho_max: float = 1e4,
    horizon: int = 8, generator=None, **cem_kwargs,
) -> tuple[torch.Tensor, torch.Tensor, list[dict]]:
    # >>> SOLUTION
    B = z0.shape[0]
    lam = torch.zeros(B, horizon)  # one multiplier per constraint (one per time step)
    rho = rho_init
    plan = None
    history: list[dict] = []
    for _ in range(n_outer):

        def cost_fn(cand: torch.Tensor, lam=lam, rho=rho) -> torch.Tensor:
            states = rollout_states(z0, cand)
            c = disk_constraint(states, center, radius)  # (B, S, H)
            linear = (lam[:, None, :] * c).sum(dim=-1)  # lam broadcast over the samples
            quadratic = rho * torch.relu(c).pow(2).sum(dim=-1)
            return task_cost(states, cand, goal) + linear + quadratic

        plan, _ = cem(cost_fn, B, horizon, init_mean=plan, generator=generator, **cem_kwargs)  # warm start
        c_plan = disk_constraint(rollout_states(z0, plan[:, None]), center, radius)[:, 0]  # (B, H)
        history.append({"lam": lam.clone(), "c": c_plan.clone(), "rho": rho})
        lam = (lam + rho * c_plan).clamp_min(0.0)  # dual ascent: violated -> lam grows
        rho = min(rho_max, rho * rho_scale)
    return plan, lam, history
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Penalty: simplest, one extra term. Failure modes: too small a weight -> the plan cuts the
#   corner (a small violation is "cheaper" than the detour); too large -> the cost landscape is a
#   cliff that dwarfs the task term (bad for gradient-based planners, fine-ish for CEM). The
#   right weight depends on the task-cost scale - which is what the Lagrangian learns.
# * Rejection (feasibility-first ranking, Deb's rule): never trades task cost against violation,
#   so a returned feasible sample is truly feasible. Failure modes: if no sample is feasible
#   (start near an obstacle, tight corridors) it degenerates to "minimize violation"; and the
#   feasible set is NOT convex (above or below the disk), so the MEAN of feasible elites can lie
#   inside the obstacle. That is why it returns the best checked sample.
# * Augmented Lagrangian (as in stable-worldmodel's LagrangianSolver):
#       L = cost + sum_i lam_i c_i + sum_i rho max(0, c_i)^2,  lam_i <- max(0, lam_i + rho c_i)
#   lam_i estimates how much constraint i "pushes back" (the KKT multiplier); it grows while the
#   constraint is violated and shrinks when there is slack. The quadratic term with growing rho
#   makes each inner problem well posed early and exact later. Differences from the reference:
#   stable-worldmodel solves each inner problem with gradient descent (Adam) on the actions and
#   updates lam with the constraint averaged over its samples; here CEM solves the inner problem
#   and lam is updated at the returned plan.
# * Subtlety of this simple form: when c_i < 0 (slack) and lam_i > 0, the lam_i c_i term REWARDS
#   extra slack, pushing plans further from the obstacle than needed until lam decays to 0. The
#   textbook (PHR) form avoids it: (rho / 2) * (max(0, lam / rho + c)^2 - (lam / rho)^2).
# * Discrete-time caveat: constraints are checked only at the predicted states; a large step can
#   "jump over" a thin obstacle. Check segments or bound the step size.
# * In a learned world model the constraint lives in latent space: either decode the latent to
#   the quantity you constrain (a probe from z to position), or learn a latent cost / safety
#   classifier - and be wary of the model being wrong near the constraint boundary (wm14).
# * Follow-ups: "Equality constraints?" (two inequalities, c <= 0 and -c <= 0); "Chance
#   constraints under uncertainty?" (tighten the radius by a margin from the ensemble spread);
#   "Which would you ship?" (rejection/penalty for hard safety with a safety filter on the
#   executed action; Lagrangian when constraint scales vary and you can afford outer iterations).
# <<< HIDE
