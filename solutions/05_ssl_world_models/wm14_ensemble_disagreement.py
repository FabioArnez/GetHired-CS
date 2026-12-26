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

# >>> HIDE
HINTS = [
    "from torch.func import stack_module_state, functional_call, vmap. "
    "params, buffers = stack_module_state(members) gives dicts of (K, ...) tensors.",
    "base = copy.deepcopy(members[0]).to('meta'); def one(p, b, z, a): return functional_call(base, (p, b), (z, a)). "
    "vmap(one, in_dims=(0, 0, None, None))(params, buffers, z, a) is (K, N, D).",
    "disagreement: preds.var(dim=0, unbiased=False).mean(dim=-1). plan_cost: loop over t, accumulate the "
    "disagreement, propagate z = preds.mean(dim=0), then (z - z_goal).pow(2).sum(-1) + beta * dis.",
]
# <<< HIDE


class Ensemble:
    def __init__(self, members: list[nn.Module]):
        # >>> SOLUTION
        self.K = len(members)
        # Stacked COPIES of every parameter / buffer: {name: (K, *shape)}.
        self.params, self.buffers = torch.func.stack_module_state(members)
        # A skeleton with no real storage: functional_call swaps the stacked tensors in.
        self.base = copy.deepcopy(members[0]).to("meta")
        # === STUB
        # # TODO: stack parameters and buffers once (torch.func.stack_module_state) and keep a
        # #       stateless skeleton: copy.deepcopy(members[0]).to("meta")
        # self.K = len(members)
        # <<< SOLUTION

    def __call__(self, z: torch.Tensor, a: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        def one_member(params, buffers, z, a):
            return torch.func.functional_call(self.base, (params, buffers), (z, a))

        # vmap maps over dim 0 of every stacked tensor; z and a are broadcast (in_dims None).
        return torch.func.vmap(one_member, in_dims=(0, 0, None, None))(self.params, self.buffers, z, a)
        # <<< SOLUTION


def disagreement(preds: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return preds.var(dim=0, unbiased=False).mean(dim=-1)  # (N,)
    # <<< SOLUTION


def plan_cost(
    ensemble: Ensemble, z0: torch.Tensor, actions: torch.Tensor, z_goal: torch.Tensor, beta: float
) -> torch.Tensor:
    # >>> SOLUTION
    z = z0
    dis = torch.zeros(z0.shape[0], dtype=z0.dtype, device=z0.device)
    for t in range(actions.shape[1]):
        preds = ensemble(z, actions[:, t])  # (K, N, D)
        dis = dis + disagreement(preds)  # epistemic uncertainty of this step
        z = preds.mean(dim=0)  # propagate the ensemble mean
    task = (z - z_goal).pow(2).sum(dim=-1)
    return task + beta * dis
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Vectorising an ensemble: vmap(functional_call) turns "run K models" into batched kernels:
#   for a Linear layer the stacked weight is (K, out, in) and vmap executes
#   torch.einsum("koi,ni->kno", W, x) + b[:, None] - exactly what you would write by hand with
#   stacked weights (bmm). The hand-written einsum is faster to trace but tied to one architecture;
#   vmap works for any module. Stack ONCE: stack_module_state copies the weights (after training
#   the members, restack), and the skeleton on the "meta" device holds no memory.
# * Why variance across members is epistemic: members trained on the same data agree where data
#   was plentiful and disagree where it was not. By the law of total variance, the predictive
#   variance = mean of member variances (aleatoric, if members predict variances) + variance of
#   member means (epistemic, this term). It shrinks with more data; aleatoric noise does not.
# * The planner-exploits-the-model problem: CEM/MPPI search for the lowest predicted cost, and a
#   model error in the right direction looks like a shortcut. Penalising disagreement
#   (+beta * dis, a pessimistic / risk-averse objective as in MOPO-style offline model-based RL)
#   keeps plans where the model is trustworthy. Rewarding it (-beta * dis, as in Plan2Explore)
#   instead drives EXPLORATION towards informative regions.
# * Active inference view: expected free energy splits into pragmatic
#   value (expected cost / log-preference - the task term) and epistemic value (expected
#   information gain about hidden states or parameters). Ensemble disagreement is a standard
#   proxy for parameter information gain, so -beta * dis is the epistemic-seeking term of EFE,
#   while +beta * dis is its risk-averse mirror image. Say which sign you want and why.
# * Mean propagation vs per-member trajectories: here every step continues from the ensemble
#   mean (cheap, one trajectory). PETS-style "trajectory sampling" rolls out each member
#   separately (K trajectories) and measures the spread of final states instead - it captures how
#   uncertainty compounds, at K times the cost. A single-model alternative with a SIGReg-trained
#   encoder: latents are pushed towards N(0, I), so ||z||^2 of imagined latents is a cheap
#   out-of-distribution score (a hypothesis worth testing, related to LaREx's latent entropy).
# * Pitfalls: loop over members (K times slower on GPU); unbiased variance with K = 2 (doubles
#   the number - fine, but be consistent); members initialised identically (zero disagreement
#   everywhere: diversity comes from different seeds / bootstraps); forgetting in_dims=None for
#   the shared inputs (vmap would try to split z across members).
# <<< HIDE
