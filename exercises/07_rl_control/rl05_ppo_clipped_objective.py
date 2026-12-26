"""rl05 · PPO Clipped Objective  (medium · 25 min)

Skills: log-space importance ratios, clipping as a trust region, diagnostics     Similar: PPO (Schulman et al., 2017)
Why it matters: PPO is the default on-policy algorithm in robotics (locomotion, sim-to-real) and in
RLHF. Being able to write its loss, say which samples get zero gradient and why, and read the
diagnostics (clip fraction, approximate KL) is expected of anyone who claims RL experience.

Problem
-------
Implement `ppo_loss(new_logp, old_logp, advantages, values, returns, entropy,
clip_eps=0.2, vf_coef=0.5, ent_coef=0.01) -> dict` for a minibatch of B samples:

    ratio   = exp(new_logp - old_logp)                    pi_new(a|s) / pi_old(a|s)
    policy  = -mean( min(ratio * A, clip(ratio, 1 - eps, 1 + eps) * A) )
    value   = 0.5 * mean( (values - returns)^2 )
    entropy = mean(entropy)
    total   = policy + vf_coef * value - ent_coef * entropy

plus two diagnostics, both detached (no gradient):

    clip_fraction = mean( |ratio - 1| > clip_eps )         (as a float fraction)
    approx_kl     = mean( (ratio - 1) - log(ratio) )        (the low-variance "k3" KL estimator)

Return a dict with keys "total", "policy", "value", "entropy", "clip_fraction", "approx_kl", each a
0-dim tensor. `new_logp`, `values` and `entropy` come from the current networks and carry gradients;
`old_logp`, `advantages` and `returns` were computed at rollout time and must be treated as constants
(no gradient may reach them, even if the caller forgot to detach them).

Examples
--------
    new_logp = old_logp = 0, advantages = [1, -1], values = returns, entropy = 0
        -> policy = 0 (= -mean(A)), value = 0, clip_fraction = 0, approx_kl = 0
    one sample with A = +2 and ratio = 1.5 (clip_eps = 0.2)
        -> policy = -min(1.5 * 2, 1.2 * 2) = -2.4, and d policy / d new_logp = 0

Shapes
------
    every input: (B,)            every output: 0-dim tensor

Aim for
-------
Compute the ratio in log space (exp of a difference, never a division of probabilities). Be ready to
explain on which side of the clip the gradient vanishes for A > 0 and for A < 0.
"""

from __future__ import annotations

import torch


def ppo_loss(
    new_logp: torch.Tensor,
    old_logp: torch.Tensor,
    advantages: torch.Tensor,
    values: torch.Tensor,
    returns: torch.Tensor,
    entropy: torch.Tensor,
    clip_eps: float = 0.2,
    vf_coef: float = 0.5,
    ent_coef: float = 0.01,
) -> dict[str, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
