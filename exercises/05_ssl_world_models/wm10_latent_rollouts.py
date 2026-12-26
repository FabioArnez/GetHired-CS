"""wm10 · Latent Rollouts and Error Growth  (medium · 25 min)

Skills: autoregressive loops, flattening time into the batch, per-horizon metrics      Similar: world-model evaluation
Why it matters: a latent world model is only useful for planning if its open-loop
("imagined") rollouts stay accurate for the planning horizon. Knowing the difference between
teacher-forced (one-step) error and open-loop error, and why the latter compounds, is core
world-model literacy - and the code is a loop you must get exactly right.

Problem
-------
A latent predictor is any callable predictor(z, a) -> z_next with z (N, D), a (N, A) and
output (N, D).

1. `rollout(predictor, z0, actions) -> (B, H, D)`: open-loop imagination. z0 (B, D), actions
   (B, H, A). Starting from z0, feed each PREDICTION back in:
       zhat_1 = f(z0, a_0),  zhat_{t+1} = f(zhat_t, a_t);   return [zhat_1, ..., zhat_H].
   Keep it differentiable (planners back-propagate through it): no in-place writes into a
   preallocated tensor, no torch.no_grad.
2. `teacher_forced(predictor, z_true, actions) -> (B, H, D)`: one-step predictions from the TRUE
   latents: out[:, t] = f(z_true[:, t], a_t), with z_true (B, H + 1, D). Make exactly ONE
   predictor call by flattening (B, H) into the batch - time steps are independent here.
3. `error_curve(pred, z_true) -> (H,)`: for pred (B, H, D) aligned with z_true[:, 1:],
   err[t] = mean over the batch of ||pred[:, t] - z_true[:, t + 1]||^2 (squared L2 over D).

Examples
--------
    true dynamics z' = z (actions 0); model f(z, a) = 1.1 z; z0 with ||z0||^2 = 1:
        open-loop error    err[t] = (1.1^(t+1) - 1)^2  -> 0.01, 0.0441, 0.1096, ...  (grows)
        teacher-forced     err[t] = 0.1^2 = 0.01 at every step                      (flat)

Shapes
------
    rollout:        z0 (B, D), actions (B, H, A) -> (B, H, D)
    teacher_forced: z_true (B, H+1, D) -> inputs (B*H, D), (B*H, A) -> (B, H, D)
    error_curve:    (B, H, D), (B, H+1, D) -> (H,)

Aim for
-------
A clean loop with torch.stack for the rollout; zero loops elsewhere.
"""

from __future__ import annotations

from typing import Callable

import torch

Predictor = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]


def rollout(predictor: Predictor, z0: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def teacher_forced(predictor: Predictor, z_true: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def error_curve(pred: torch.Tensor, z_true: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
