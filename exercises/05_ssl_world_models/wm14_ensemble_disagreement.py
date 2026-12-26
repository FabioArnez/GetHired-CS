"""wm14 · Ensemble Disagreement as an Epistemic Planning Cost  (medium · 30 min)

Skills: torch.func (stack_module_state, functional_call, vmap), variance across members     Similar: PETS, MOPO, Plan2Explore
Why it matters: planners exploit world-model errors - they find action sequences where the
model is wrong in their favour. The standard fix is to measure epistemic uncertainty with an
ensemble and add it to the planning cost. Evaluating K models in one vectorised call (instead
of a Python loop) is the modern PyTorch idiom, and the uncertainty term is where planning meets
active inference: the "epistemic value" of expected free energy.

Problem
-------
Each ensemble member is an nn.Module with the same architecture, called as member(z, a) ->
z_next, with z (N, D), a (N, A) -> (N, D).

1. `Ensemble(members)`: in __init__, stack the members' parameters and buffers ONCE with
   torch.func.stack_module_state, and keep a stateless copy of one member (moved to the "meta"
   device) as the function skeleton. `ensemble(z, a) -> (K, N, D)`: all K members' predictions
   in ONE vmapped torch.func.functional_call (vmap over the stacked parameters and buffers,
   in_dims=(0, 0, None, None); z and a are shared by every member).
2. `disagreement(preds) -> (N,)`: for preds (K, N, D), the variance across members (population
   variance, unbiased=False) averaged over the D latent dimensions.
3. `plan_cost(ensemble, z0, actions, z_goal, beta) -> (N,)`: z0 (N, D), actions (N, H, A),
   z_goal (D,) or (N, D). Roll out with the ENSEMBLE MEAN: at each step t,
       preds = ensemble(z_t, a_t);  dis += disagreement(preds);  z_{t+1} = preds.mean(0)
   and return ||z_H - z_goal||^2 + beta * (sum of the H disagreements).

Examples
--------
    K identical members                  -> disagreement 0, plan_cost = task cost
    members agree everywhere except in a "bump" region they never saw:
        beta = 0  : the straight path through the bump and a detour around it cost the same
        beta > 0  : the detour is cheaper -> the planner avoids the unknown region

Shapes
------
    stacked params: {name: (K, *shape)}   preds (K, N, D) -> disagreement (N,)
    actions (N, H, A) -> plan_cost (N,)

Aim for
-------
No Python loop over members. Explain why vmap(functional_call) and a batched einsum over
stacked weights are the same computation.
"""

from __future__ import annotations

import copy

import torch
import torch.nn as nn


class Ensemble:
    def __init__(self, members: list[nn.Module]):
        # TODO: stack parameters and buffers once (torch.func.stack_module_state) and keep a
        #       stateless skeleton: copy.deepcopy(members[0]).to("meta")
        self.K = len(members)

    def __call__(self, z: torch.Tensor, a: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


def disagreement(preds: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def plan_cost(
    ensemble: Ensemble, z0: torch.Tensor, actions: torch.Tensor, z_goal: torch.Tensor, beta: float
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
