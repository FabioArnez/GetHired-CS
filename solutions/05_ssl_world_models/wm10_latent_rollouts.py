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

# >>> HIDE
HINTS = [
    "rollout: z = z0; preds = []; for t in range(H): z = predictor(z, actions[:, t]); preds.append(z). "
    "Return torch.stack(preds, dim=1).",
    "teacher_forced: inputs are z_true[:, :-1] (B, H, D) and actions (B, H, A). reshape both to (B * H, ...), "
    "call the predictor once, reshape back to (B, H, D).",
    "error_curve: (pred - z_true[:, 1:]).pow(2).sum(-1) is (B, H); mean over dim 0.",
]
# <<< HIDE


def rollout(predictor: Predictor, z0: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    z = z0
    preds = []
    for t in range(actions.shape[1]):
        z = predictor(z, actions[:, t])  # feed the model's own prediction back in
        preds.append(z)
    return torch.stack(preds, dim=1)  # (B, H, D); stack keeps the autograd graph intact
    # <<< SOLUTION


def teacher_forced(predictor: Predictor, z_true: torch.Tensor, actions: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    B, H, A = actions.shape
    D = z_true.shape[-1]
    z_in = z_true[:, :-1].reshape(B * H, D)  # every step starts from the TRUE latent
    out = predictor(z_in, actions.reshape(B * H, A))  # one call: steps are independent
    return out.reshape(B, H, D)
    # <<< SOLUTION


def error_curve(pred: torch.Tensor, z_true: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return (pred - z_true[:, 1:]).pow(2).sum(dim=-1).mean(dim=0)  # (H,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: rollout is H SEQUENTIAL predictor calls on B samples (cannot be parallelised over time);
#   teacher forcing is ONE call on B * H samples. That asymmetry is why training usually uses
#   teacher forcing (LeWM predicts one step from true context embeddings) and why long imagined
#   rollouts are expensive at planning time (samples x horizon x iterations - wm11).
# * Why open-loop error compounds: with e_t = zhat_t - z_t and a model f_hat = f + delta,
#       e_{t+1} = f_hat(zhat_t) - f(z_t) ~ J e_t + delta(z_t)
#   so errors are propagated by the Jacobian J and a new model error is added each step. With
#   |J| >= 1 (e.g. identity-like latent dynamics) errors grow at least linearly, and
#   geometrically in expanding directions. The example: e_t = (1.1^t - 1) z0.
# * Distribution shift: after a few steps the predictor is fed its own outputs, which may leave
#   the region of latent space it was trained on (exposure bias). Remedies: multi-step /
#   rollout losses during training, scheduled sampling, short planning horizons with
#   receding-horizon replanning (wm11), and penalising imagined states that look
#   out-of-distribution - e.g. ensemble disagreement (wm14) or, with a SIGReg-trained
#   encoder whose latents are ~N(0, I), a latent-density score.
# * Pitfalls: preallocating out = torch.zeros(B, H, D) and writing out[:, t] = z works but
#   in-place writes into a leaf-like buffer are easy to get wrong with autograd; zip-ing over
#   actions along the batch axis instead of time; off-by-one between pred[:, t] and
#   z_true[:, t + 1]; .view on a non-contiguous slice (use reshape).
# * Follow-ups: "How do you evaluate a world model without a planner?" (per-horizon latent error
#   curves like this one, plus decoding / probing predicted latents); "How does LeWM roll out
#   with a history of 3 frames?" (keep a sliding window of the last `history` embeddings and
#   append each prediction); "Error bars?" (repeat over seeds; report the curve, not one number).
# <<< HIDE
